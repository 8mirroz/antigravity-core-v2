from __future__ import annotations

import json
import subprocess
from dataclasses import asdict, dataclass, field
from enum import StrEnum
from pathlib import Path
from typing import Any
from uuid import uuid4

from .contracts import AgentInput, AgentOutput
from .observability import emit_event
from .runtime_providers.base import RuntimeProvider


class ChildTaskState(StrEnum):
    CREATED = "created"
    RUNNING = "running"
    COMPLETED = "completed"
    FAILED = "failed"
    BLOCKED = "blocked"


@dataclass
class ChildTaskSpec:
    child_id: str
    parent_run_id: str
    stage_id: str
    role: str
    mode: str
    objective: str
    context_packet: dict[str, Any]
    parent_tool_allowlist: list[str]
    parent_mcp_profiles: list[str]
    depth: int
    resume_token: str | None = None


@dataclass
class ChildPolicy:
    tool_allowlist: list[str]
    mcp_profiles: list[str]
    workspace_policy: str


@dataclass
class ChildTaskResult:
    child_id: str
    status: str
    summary: str
    completed_work: str
    remaining_work: str
    artifacts: list[str]
    risks: list[str]
    verification: dict[str, Any]
    next_action: str
    resume_token: str
    resumed: bool
    workspace_path: str | None = None

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


class ChildTaskStore:
    """Persist only the child handoff contract, never provider transcripts."""

    def __init__(self, repo_root: Path) -> None:
        self.path = Path(repo_root) / ".agent/runtime/child-tasks.json"

    def load(self) -> dict[str, Any]:
        if not self.path.exists():
            return {"tasks": {}}
        try:
            payload = json.loads(self.path.read_text(encoding="utf-8"))
        except (OSError, json.JSONDecodeError):
            return {"tasks": {}}
        return payload if isinstance(payload, dict) and isinstance(payload.get("tasks"), dict) else {"tasks": {}}

    def get(self, child_id: str) -> dict[str, Any] | None:
        row = self.load()["tasks"].get(child_id)
        return dict(row) if isinstance(row, dict) else None

    def save(self, child_id: str, payload: dict[str, Any]) -> None:
        state = self.load()
        state["tasks"][child_id] = payload
        self.path.parent.mkdir(parents=True, exist_ok=True)
        temporary = self.path.with_suffix(".tmp")
        temporary.write_text(json.dumps(state, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        temporary.replace(self.path)


class ChildWorkspaceManager:
    """Issue isolated git worktrees for write-capable child tasks."""

    def __init__(self, repo_root: Path) -> None:
        self.repo_root = Path(repo_root)

    def lease(self, child_id: str, workspace_policy: str) -> str | None:
        if workspace_policy != "isolated_worktree":
            return None
        check = subprocess.run(
            ["git", "-C", str(self.repo_root), "rev-parse", "--is-inside-work-tree"],
            capture_output=True,
            text=True,
            check=False,
        )
        if check.returncode != 0 or check.stdout.strip() != "true":
            raise RuntimeError("worker child requires a git worktree-capable repository")
        target = self.repo_root / ".agent/runtime/worktrees" / child_id
        if target.exists():
            return str(target)
        target.parent.mkdir(parents=True, exist_ok=True)
        result = subprocess.run(
            ["git", "-C", str(self.repo_root), "worktree", "add", "--detach", str(target), "HEAD"],
            capture_output=True,
            text=True,
            check=False,
        )
        if result.returncode != 0:
            raise RuntimeError((result.stderr or result.stdout or "git worktree add failed").strip())
        return str(target)


class ChildRuntime:
    """Parent-owned child execution with depth, policy, persistence, and leases."""

    _MODE_TOOLS = {
        "explore": {"memory_read", "retriever", "wiki_query", "workspace_read"},
        "review": {"memory_read", "retriever", "wiki_query", "workspace_read", "verification"},
        "worker": {"memory_read", "retriever", "workspace_read", "workspace_write", "tool_execution"},
    }
    _MODE_MCP = {
        "explore": {"core"},
        "review": {"core"},
        "worker": {"core", "workspace"},
    }
    _STAGE_MODE = {"plan": "explore", "sprint": "worker", "integrate": "worker", "audit": "review"}

    def __init__(self, repo_root: Path, *, workspace_manager: ChildWorkspaceManager | None = None) -> None:
        self.repo_root = Path(repo_root)
        self.store = ChildTaskStore(self.repo_root)
        self.workspace_manager = workspace_manager or ChildWorkspaceManager(self.repo_root)

    def resolve_policy(self, spec: ChildTaskSpec) -> ChildPolicy:
        mode = str(spec.mode).strip().lower()
        if mode not in self._MODE_TOOLS:
            raise ValueError(f"unsupported child mode '{mode}'")
        tools = [tool for tool in spec.parent_tool_allowlist if tool in self._MODE_TOOLS[mode]]
        profiles = [profile for profile in spec.parent_mcp_profiles if profile in self._MODE_MCP[mode]]
        return ChildPolicy(
            tool_allowlist=tools,
            mcp_profiles=profiles,
            workspace_policy="isolated_worktree" if mode == "worker" else "read_only",
        )

    def specs_for_parent(self, agent_input: AgentInput) -> list[ChildTaskSpec]:
        route = agent_input.route_decision if isinstance(agent_input.route_decision, dict) else {}
        workflow = route.get("registry_workflow_context") if isinstance(route.get("registry_workflow_context"), dict) else {}
        stages = workflow.get("stage_ids") if isinstance(workflow.get("stage_ids"), list) else []
        agents = workflow.get("stage_agents") if isinstance(workflow.get("stage_agents"), list) else []
        parent_tools = route.get("tool_allowlist") if isinstance(route.get("tool_allowlist"), list) else []
        parent_mcp = route.get("mcp_profiles") if isinstance(route.get("mcp_profiles"), list) else []
        if not parent_mcp and route.get("mcp_profile"):
            parent_mcp = [str(route["mcp_profile"])]
        return [
            ChildTaskSpec(
                child_id=f"{agent_input.run_id}:{stage_id}",
                parent_run_id=agent_input.run_id,
                stage_id=str(stage_id),
                role=str(agents[index]) if index < len(agents) else "workflow-child",
                mode=self._STAGE_MODE.get(str(stage_id), "review"),
                objective=agent_input.objective,
                context_packet={"plan_steps": list(agent_input.plan_steps), "route": route},
                parent_tool_allowlist=[str(tool) for tool in parent_tools],
                parent_mcp_profiles=[str(profile) for profile in parent_mcp],
                depth=1,
            )
            for index, stage_id in enumerate(stages)
        ]

    def execute_parent(
        self,
        agent_input: AgentInput,
        *,
        provider: RuntimeProvider,
        runtime_profile: str | None,
    ) -> AgentOutput:
        specs = self.specs_for_parent(agent_input)
        if not specs:
            return AgentOutput(
                status="blocked",
                diff_summary="Parent/child runtime blocked: no child stages resolved for the workflow.",
                test_report={"status": "blocked", "child_task_count": 0},
                artifacts=[],
                next_action="Configure at least one registry workflow stage before enabling parent/child execution.",
                meta={"parent_child_runtime": {"version": "v1", "children": []}},
            )
        results = [self.execute_spec(spec, provider=provider, runtime_profile=runtime_profile) for spec in specs]
        failed = [item for item in results if item.status not in {ChildTaskState.COMPLETED.value}]
        verification_statuses = [str(item.verification.get("status") or "not-run") for item in results]
        verification_status = "pass" if verification_statuses and all(status in {"pass", "ok"} for status in verification_statuses) else "not-run"
        return AgentOutput(
            status="completed" if not failed else "blocked",
            diff_summary="\n".join(f"[{item.status}] {item.child_id}: {item.summary}" for item in results),
            test_report={
                "status": verification_status if not failed else "blocked",
                "child_task_count": len(results),
                "child_statuses": verification_statuses,
            },
            artifacts=[artifact for item in results for artifact in item.artifacts],
            next_action="Review and apply worker worktree leases." if any(item.workspace_path for item in results) else "Review child summaries.",
            meta={"parent_child_runtime": {"version": "v1", "children": [item.to_dict() for item in results]}},
        )

    def execute_spec(
        self,
        spec: ChildTaskSpec,
        *,
        provider: RuntimeProvider,
        runtime_profile: str | None = None,
    ) -> ChildTaskResult:
        if spec.depth > 1:
            return self._blocked(spec, "Child delegation blocked: max_depth=1.")
        previous = self.store.get(spec.child_id)
        if previous and previous.get("status") == ChildTaskState.COMPLETED.value:
            return self._from_record(previous, resumed=True)

        policy = self.resolve_policy(spec)
        resume_token = str((previous or {}).get("resume_token") or spec.resume_token or uuid4())
        try:
            workspace_path = self.workspace_manager.lease(spec.child_id, policy.workspace_policy)
        except RuntimeError as exc:
            return self._blocked(spec, str(exc), resume_token=resume_token)

        record = {"spec": asdict(spec), "status": ChildTaskState.RUNNING.value, "resume_token": resume_token}
        self.store.save(spec.child_id, record)
        emit_event("child_task_started", {"run_id": spec.parent_run_id, "child_id": spec.child_id, "stage_id": spec.stage_id, "mode": spec.mode, "workspace_policy": policy.workspace_policy, "tool_policy": policy.tool_allowlist})
        child_input = AgentInput(
            run_id=spec.child_id,
            objective=spec.objective,
            plan_steps=list(spec.context_packet.get("plan_steps") or []),
            route_decision={
                **dict(spec.context_packet.get("route") or {}),
                "parent_run_id": spec.parent_run_id,
                "stage_id": spec.stage_id,
                "child_context": {"role": spec.role, "mode": spec.mode, "depth": spec.depth, "resume_token": resume_token},
                "tool_allowlist": policy.tool_allowlist,
                "mcp_profiles": policy.mcp_profiles,
                "workspace_policy": policy.workspace_policy,
                "workspace_path": workspace_path,
            },
            parent_run_id=spec.parent_run_id,
            stage_id=spec.stage_id,
            child_context={"role": spec.role, "mode": spec.mode, "depth": spec.depth, "resume_token": resume_token},
        )
        try:
            output = provider.run(child_input, repo_root=Path(workspace_path or self.repo_root), runtime_profile=runtime_profile)
            result = self._result_from_output(spec, output, resume_token, workspace_path)
        except Exception as exc:
            result = ChildTaskResult(spec.child_id, ChildTaskState.FAILED.value, str(exc), "", "", [], [str(exc)], {"status": "error"}, "Inspect child provider error.", resume_token, False, workspace_path)
        self.store.save(spec.child_id, {"spec": asdict(spec), **result.to_dict()})
        emit_event("child_task_completed" if result.status == ChildTaskState.COMPLETED.value else "child_task_failed", {"run_id": spec.parent_run_id, "child_id": spec.child_id, "stage_id": spec.stage_id, "status": result.status, "workspace_policy": policy.workspace_policy})
        return result

    def _blocked(self, spec: ChildTaskSpec, message: str, *, resume_token: str | None = None) -> ChildTaskResult:
        token = resume_token or str(uuid4())
        result = ChildTaskResult(spec.child_id, ChildTaskState.BLOCKED.value, message, "", "", [], [message], {"status": "blocked"}, "Resolve the child policy violation.", token, False)
        self.store.save(spec.child_id, {"spec": asdict(spec), **result.to_dict()})
        emit_event("child_task_blocked", {"run_id": spec.parent_run_id, "child_id": spec.child_id, "stage_id": spec.stage_id, "reason": message})
        return result

    @staticmethod
    def _result_from_output(spec: ChildTaskSpec, output: AgentOutput, resume_token: str, workspace_path: str | None) -> ChildTaskResult:
        completed = output.status in {"completed", "ok", "pass"}
        return ChildTaskResult(
            child_id=spec.child_id,
            status=ChildTaskState.COMPLETED.value if completed else ChildTaskState.FAILED.value,
            summary=output.diff_summary,
            completed_work=output.diff_summary if completed else "",
            remaining_work="" if completed else output.next_action,
            artifacts=list(output.artifacts),
            risks=[] if completed else [output.diff_summary],
            verification=dict(output.test_report),
            next_action=output.next_action,
            resume_token=resume_token,
            resumed=False,
            workspace_path=workspace_path,
        )

    @staticmethod
    def _from_record(record: dict[str, Any], *, resumed: bool) -> ChildTaskResult:
        fields = {key: record.get(key) for key in ChildTaskResult.__dataclass_fields__}
        fields["resumed"] = resumed
        return ChildTaskResult(**fields)
