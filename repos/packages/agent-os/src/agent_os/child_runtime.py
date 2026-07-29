from __future__ import annotations

import json
import subprocess
import time
from dataclasses import asdict, dataclass, field
try:
    from enum import StrEnum
except ImportError:
    from enum import Enum
    class StrEnum(str, Enum):
        pass
from pathlib import Path

from typing import Any
from uuid import uuid4

from .contracts import (
    STAGE_HANDOFF_SCHEMAS,
    AgentInput,
    AgentOutput,
    validate_handoff_contract,
)
from .observability import emit_event
from .runtime_providers.base import RuntimeProvider
from .swarm.lease_manager import WorktreeLeaseManager


class ChildTaskState(StrEnum):
    CREATED = "created"
    RUNNING = "running"
    COMPLETED = "completed"
    FAILED = "failed"
    BLOCKED = "blocked"
    CANCELLED = "cancelled"
    EXPIRED = "expired"
    ABANDONED = "abandoned"


class WorkflowVerdict(StrEnum):
    SUCCEEDED = "succeeded"
    BLOCKED = "blocked"
    FAILED = "failed"
    CANCELLED = "cancelled"


class SchedulerStatus(StrEnum):
    COMPLETED = "completed"
    BLOCKED = "blocked"
    FAILED = "failed"
    CANCELLED = "cancelled"


class ExecutionStatus(StrEnum):
    SUCCEEDED = "succeeded"
    ACKNOWLEDGED = "acknowledged"
    FAILED = "failed"
    SKIPPED = "skipped"


class ContractStatus(StrEnum):
    VALID = "valid"
    MISSING = "missing"
    INVALID = "invalid"


class VerificationStatus(StrEnum):
    PASSED = "passed"
    FAILED = "failed"
    NOT_RUN = "not_run"
    SKIPPED_ALLOWED = "skipped_allowed"


class IntegrationStatus(StrEnum):
    APPLIED = "applied"
    PENDING = "pending"
    CONFLICT = "conflict"
    NOT_APPLICABLE = "not_applicable"


class ReasonCode(StrEnum):
    SUCCESS = "SUCCESS"
    REQUIRED_HANDOFF_MISSING = "REQUIRED_HANDOFF_MISSING"
    HANDOFF_SCHEMA_INVALID = "HANDOFF_SCHEMA_INVALID"
    HANDOFF_SEMANTIC_INVALID = "HANDOFF_SEMANTIC_INVALID"
    NO_ELIGIBLE_PROVIDER = "NO_ELIGIBLE_PROVIDER"
    PROVIDER_EXECUTION_FAILED = "PROVIDER_EXECUTION_FAILED"
    VERIFICATION_FAILED = "VERIFICATION_FAILED"
    VERIFICATION_REQUIRED_NOT_RUN = "VERIFICATION_REQUIRED_NOT_RUN"
    WORKSPACE_LEASE_EXPIRED = "WORKSPACE_LEASE_EXPIRED"
    WORKSPACE_CONFLICT = "WORKSPACE_CONFLICT"
    POLICY_VIOLATION = "POLICY_VIOLATION"
    STAGE_NOT_RESOLVED = "STAGE_NOT_RESOLVED"


EXIT_CODES: dict[str, int] = {
    ReasonCode.SUCCESS.value: 0,
    ReasonCode.STAGE_NOT_RESOLVED.value: 2,
    ReasonCode.REQUIRED_HANDOFF_MISSING.value: 3,
    ReasonCode.HANDOFF_SCHEMA_INVALID.value: 3,
    ReasonCode.HANDOFF_SEMANTIC_INVALID.value: 3,
    ReasonCode.NO_ELIGIBLE_PROVIDER.value: 3,
    ReasonCode.VERIFICATION_FAILED.value: 4,
    ReasonCode.VERIFICATION_REQUIRED_NOT_RUN.value: 4,
    ReasonCode.PROVIDER_EXECUTION_FAILED.value: 5,
    ReasonCode.WORKSPACE_CONFLICT.value: 6,
    ReasonCode.WORKSPACE_LEASE_EXPIRED.value: 6,
    ReasonCode.POLICY_VIOLATION.value: 7,
}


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
    handoff_required: bool = True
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
    lease_id: str | None = None
    fence_token: str | None = None
    contract_status: str = ContractStatus.MISSING.value
    contract_payload: dict[str, Any] | None = None
    contract_validation_error: str | None = None
    resume_count: int = 0
    previous_attempt_id: str | None = None

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


class ChildTaskStore:
    """Persist only the child handoff contract and execution result state."""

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
    """Legacy compatibility wrapper over WorktreeLeaseManager."""

    def __init__(self, repo_root: Path) -> None:
        self.lease_manager = WorktreeLeaseManager(repo_root)

    def lease(self, child_id: str, workspace_policy: str, parent_run_id: str = "parent-run") -> tuple[str | None, str | None, str | None]:
        if workspace_policy != "isolated_worktree":
            return None, None, None
        record = self.lease_manager.acquire_lease(child_id=child_id, parent_run_id=parent_run_id)
        return record.workspace_path, record.lease_id, record.fence_token


class ChildRuntime:
    """Parent-owned child execution with depth, policy, persistence, leases, and contract validation."""

    _MODE_TOOLS = {
        "explore": {"memory_read", "research_web_read", "retriever", "wiki_query", "workspace_read"},
        "review": {"memory_read", "retriever", "wiki_query", "workspace_read", "verification"},
        "worker": {"memory_read", "retriever", "workspace_read", "workspace_write", "tool_execution"},
    }
    _MODE_MCP = {
        "explore": {"core", "data-scraping", "knowledge"},
        "review": {"core"},
        "worker": {"core", "workspace"},
    }
    _STAGE_MODE = {"plan": "explore", "sprint": "worker", "integrate": "worker", "audit": "review"}

    def __init__(
        self,
        repo_root: Path,
        *,
        workspace_manager: ChildWorkspaceManager | None = None,
        lease_manager: WorktreeLeaseManager | None = None,
    ) -> None:
        self.repo_root = Path(repo_root)
        self.store = ChildTaskStore(self.repo_root)
        self.lease_manager = lease_manager or WorktreeLeaseManager(self.repo_root)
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

        handoff_req = bool(route.get("require_contract", True))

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
                handoff_required=handoff_req,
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
            reason = ReasonCode.STAGE_NOT_RESOLVED.value
            exit_code = EXIT_CODES.get(reason, 2)
            return AgentOutput(
                status="blocked",
                diff_summary="Parent/child runtime blocked: no child stages resolved for the workflow.",
                test_report={
                    "status": "blocked",
                    "child_task_count": 0,
                    "workflow_verdict": WorkflowVerdict.BLOCKED.value,
                    "reason_code": reason,
                    "exit_code": exit_code,
                },
                artifacts=[],
                next_action="Configure at least one registry workflow stage before enabling parent/child execution.",
                meta={
                    "parent_child_runtime": {
                        "version": "v2",
                        "scheduler_status": SchedulerStatus.BLOCKED.value,
                        "execution_status": ExecutionStatus.SKIPPED.value,
                        "contract_status": ContractStatus.MISSING.value,
                        "verification_status": VerificationStatus.NOT_RUN.value,
                        "integration_status": IntegrationStatus.NOT_APPLICABLE.value,
                        "workflow_verdict": WorkflowVerdict.BLOCKED.value,
                        "reason_code": reason,
                        "exit_code": exit_code,
                        "children": [],
                    }
                },
            )

        # Provider Capability Validation
        provider_name = getattr(provider, "name", "unknown")
        is_ack_provider = provider_name in {"agent_os_python"}

        # Check if provider can execute worker/write tasks
        has_worker_stage = any(spec.mode == "worker" for spec in specs)
        if is_ack_provider and has_worker_stage:
            reason = ReasonCode.NO_ELIGIBLE_PROVIDER.value
            exit_code = EXIT_CODES.get(reason, 3)
            return AgentOutput(
                status="blocked",
                diff_summary=f"Parent/child execution blocked: provider '{provider_name}' is acknowledgement-only and cannot execute worker stages.",
                test_report={
                    "status": "blocked",
                    "child_task_count": len(specs),
                    "workflow_verdict": WorkflowVerdict.BLOCKED.value,
                    "reason_code": reason,
                    "exit_code": exit_code,
                },
                artifacts=[],
                next_action="Route execution to a provider that supports execution, workspace writes, and testing.",
                meta={
                    "parent_child_runtime": {
                        "version": "v2",
                        "scheduler_status": SchedulerStatus.BLOCKED.value,
                        "execution_status": ExecutionStatus.ACKNOWLEDGED.value,
                        "contract_status": ContractStatus.MISSING.value,
                        "verification_status": VerificationStatus.NOT_RUN.value,
                        "integration_status": IntegrationStatus.NOT_APPLICABLE.value,
                        "workflow_verdict": WorkflowVerdict.BLOCKED.value,
                        "reason_code": reason,
                        "exit_code": exit_code,
                        "children": [],
                    }
                },
            )

        results = [self.execute_spec(spec, provider=provider, runtime_profile=runtime_profile) for spec in specs]
        failed = [item for item in results if item.status not in {ChildTaskState.COMPLETED.value}]

        # Handoff Contract Gate: Check required handoffs
        missing_handoffs = [item for item in results if item.contract_status != ContractStatus.VALID.value]

        # Determine Status Dimensions
        scheduler_status = SchedulerStatus.COMPLETED.value
        execution_status = ExecutionStatus.ACKNOWLEDGED.value if is_ack_provider else (ExecutionStatus.SUCCEEDED.value if not failed else ExecutionStatus.FAILED.value)
        contract_status = ContractStatus.VALID.value if not missing_handoffs else ContractStatus.MISSING.value
        verification_statuses = [str(item.verification.get("status") or "not-run") for item in results]

        if is_ack_provider:
            verification_status = VerificationStatus.NOT_RUN.value
        elif verification_statuses and all(s in {"pass", "ok", "passed"} for s in verification_statuses):
            verification_status = VerificationStatus.PASSED.value
        else:
            verification_status = VerificationStatus.NOT_RUN.value

        integration_status = IntegrationStatus.PENDING.value if any(item.workspace_path for item in results) else IntegrationStatus.NOT_APPLICABLE.value

        # Calculate Final Workflow Verdict and Reason Code
        if missing_handoffs and any(spec.handoff_required for spec in specs):
            workflow_verdict = WorkflowVerdict.BLOCKED.value
            reason_code = ReasonCode.REQUIRED_HANDOFF_MISSING.value
        elif failed:
            workflow_verdict = WorkflowVerdict.FAILED.value
            reason_code = ReasonCode.PROVIDER_EXECUTION_FAILED.value
        else:
            workflow_verdict = WorkflowVerdict.SUCCEEDED.value
            reason_code = ReasonCode.SUCCESS.value

        exit_code = EXIT_CODES.get(reason_code, 0)
        overall_status = "completed" if workflow_verdict == WorkflowVerdict.SUCCEEDED.value else "blocked"

        return AgentOutput(
            status=overall_status,
            diff_summary="\n".join(f"[{item.status}] [{item.contract_status}] {item.child_id}: {item.summary}" for item in results),
            test_report={
                "status": "not-run" if is_ack_provider else ("pass" if workflow_verdict == WorkflowVerdict.SUCCEEDED.value else "blocked"),
                "child_task_count": len(results),
                "child_statuses": verification_statuses,
                "workflow_verdict": workflow_verdict,
                "reason_code": reason_code,
                "exit_code": exit_code,
            },
            artifacts=[artifact for item in results for artifact in item.artifacts],
            next_action="Review and apply worker worktree leases." if any(item.workspace_path for item in results) else "Review child summaries.",
            meta={
                "parent_child_runtime": {
                    "version": "v2",
                    "scheduler_status": scheduler_status,
                    "execution_status": execution_status,
                    "contract_status": contract_status,
                    "verification_status": verification_status,
                    "integration_status": integration_status,
                    "workflow_verdict": workflow_verdict,
                    "reason_code": reason_code,
                    "exit_code": exit_code,
                    "children": [item.to_dict() for item in results],
                }
            },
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
            previous_token = str(previous.get("resume_token") or "")
            attempt_count = int(previous.get("resume_count", 0)) + 1
            previous_id = str(previous.get("child_id") or "")

            emit_event(
                "child_task_resume_requested",
                {"run_id": spec.parent_run_id, "child_id": spec.child_id, "resume_token": previous_token},
            )
            res = self._from_record(previous, resumed=True)
            res.resume_count = attempt_count
            res.previous_attempt_id = previous_id

            emit_event(
                "child_task_resumed",
                {"run_id": spec.parent_run_id, "child_id": spec.child_id, "resume_token": previous_token, "resume_count": attempt_count},
            )
            return res

        policy = self.resolve_policy(spec)
        resume_token = str((previous or {}).get("resume_token") or spec.resume_token or uuid4())

        workspace_path = None
        lease_id = None
        fence_token = None
        if policy.workspace_policy == "isolated_worktree":
            try:
                rec = self.lease_manager.acquire_lease(spec.child_id, parent_run_id=spec.parent_run_id)
                workspace_path = rec.workspace_path
                lease_id = rec.lease_id
                fence_token = rec.fence_token
            except RuntimeError as exc:
                return self._blocked(spec, str(exc), resume_token=resume_token)

        record = {
            "spec": asdict(spec),
            "status": ChildTaskState.RUNNING.value,
            "resume_token": resume_token,
            "lease_id": lease_id,
            "fence_token": fence_token,
        }
        self.store.save(spec.child_id, record)
        emit_event(
            "child_task_started",
            {
                "run_id": spec.parent_run_id,
                "child_id": spec.child_id,
                "stage_id": spec.stage_id,
                "mode": spec.mode,
                "workspace_policy": policy.workspace_policy,
                "tool_policy": policy.tool_allowlist,
                "lease_id": lease_id,
            },
        )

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
                "lease_id": lease_id,
                "fence_token": fence_token,
            },
            parent_run_id=spec.parent_run_id,
            stage_id=spec.stage_id,
            child_context={"role": spec.role, "mode": spec.mode, "depth": spec.depth, "resume_token": resume_token},
        )

        try:
            output = provider.run(child_input, repo_root=Path(workspace_path or self.repo_root), runtime_profile=runtime_profile)
            result = self._result_from_output(spec, output, resume_token, workspace_path, lease_id, fence_token)
        except Exception as exc:
            result = ChildTaskResult(
                child_id=spec.child_id,
                status=ChildTaskState.FAILED.value,
                summary=str(exc),
                completed_work="",
                remaining_work="",
                artifacts=[],
                risks=[str(exc)],
                verification={"status": "error"},
                next_action="Inspect child provider error.",
                resume_token=resume_token,
                resumed=False,
                workspace_path=workspace_path,
                lease_id=lease_id,
                fence_token=fence_token,
                contract_status=ContractStatus.MISSING.value,
            )

        self.store.save(spec.child_id, {"spec": asdict(spec), **result.to_dict()})
        emit_event(
            "child_task_completed" if result.status == ChildTaskState.COMPLETED.value else "child_task_failed",
            {
                "run_id": spec.parent_run_id,
                "child_id": spec.child_id,
                "stage_id": spec.stage_id,
                "status": result.status,
                "contract_status": result.contract_status,
                "workspace_policy": policy.workspace_policy,
            },
        )
        return result

    def _blocked(self, spec: ChildTaskSpec, message: str, *, resume_token: str | None = None) -> ChildTaskResult:
        token = resume_token or str(uuid4())
        result = ChildTaskResult(
            child_id=spec.child_id,
            status=ChildTaskState.BLOCKED.value,
            summary=message,
            completed_work="",
            remaining_work="",
            artifacts=[],
            risks=[message],
            verification={"status": "blocked"},
            next_action="Resolve the child policy violation.",
            resume_token=token,
            resumed=False,
            contract_status=ContractStatus.MISSING.value,
        )
        self.store.save(spec.child_id, {"spec": asdict(spec), **result.to_dict()})
        emit_event("child_task_blocked", {"run_id": spec.parent_run_id, "child_id": spec.child_id, "stage_id": spec.stage_id, "reason": message})
        return result

    @staticmethod
    def _result_from_output(
        spec: ChildTaskSpec,
        output: AgentOutput,
        resume_token: str,
        workspace_path: str | None,
        lease_id: str | None,
        fence_token: str | None,
    ) -> ChildTaskResult:
        completed = output.status in {"completed", "ok", "pass"}

        # Check handoff contract inside output artifacts or meta
        contract_payload = None
        if isinstance(output.meta, dict) and isinstance(output.meta.get("handoff_contract"), dict):
            contract_payload = output.meta["handoff_contract"]
        elif output.artifacts:
            for art in output.artifacts:
                if isinstance(art, dict) and "schema" in art:
                    contract_payload = art
                    break

        contract_status = ContractStatus.MISSING.value
        validation_error = None

        if contract_payload:
            valid, err = validate_handoff_contract(contract_payload, stage_id=spec.stage_id)
            if valid:
                contract_status = ContractStatus.VALID.value
            else:
                contract_status = ContractStatus.INVALID.value
                validation_error = err
        elif not spec.handoff_required:
            contract_status = ContractStatus.VALID.value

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
            lease_id=lease_id,
            fence_token=fence_token,
            contract_status=contract_status,
            contract_payload=contract_payload,
            contract_validation_error=validation_error,
        )

    @staticmethod
    def _from_record(record: dict[str, Any], *, resumed: bool) -> ChildTaskResult:
        fields = {}
        for k in ChildTaskResult.__dataclass_fields__:
            if k in record:
                fields[k] = record[k]
        fields["resumed"] = resumed
        return ChildTaskResult(**fields)
