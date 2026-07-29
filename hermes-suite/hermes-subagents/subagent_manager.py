import subprocess
import json
from typing import Dict, Any, List


class HermesChildTaskAdapter:
    """Compatibility boundary for Agent-OS parent/child task envelopes.

    Hermes remains an external subprocess transport. This adapter makes its
    input/output shape safe to consume from the Agent-OS scheduler without
    promoting Hermes to a runtime provider or granting additional tools.
    """

    _MODES = {"explore", "worker", "review"}
    _SUMMARY_FIELDS = ("summary", "completed_work", "remaining_work", "artifacts", "risks", "verification", "next_action")

    @classmethod
    def to_payload(cls, child_task: Dict[str, Any]) -> Dict[str, Any]:
        required = ("child_id", "parent_run_id", "role", "mode", "objective", "depth")
        missing = [name for name in required if not child_task.get(name)]
        if missing:
            raise ValueError(f"Child task missing required fields: {', '.join(missing)}")
        mode = str(child_task["mode"])
        if mode not in cls._MODES:
            raise ValueError(f"Unsupported child mode: {mode}")
        if int(child_task["depth"]) != 1:
            raise ValueError("Hermes child tasks require max_depth=1")
        workspace_policy = str(child_task.get("workspace_policy") or "read_only")
        if mode == "worker" and workspace_policy != "isolated_worktree":
            raise ValueError("Hermes worker child requires isolated_worktree")
        return {"type": "child_task", "payload": dict(child_task)}

    @classmethod
    def to_summary(cls, result: Dict[str, Any]) -> Dict[str, Any]:
        return {field: result.get(field, [] if field in {"artifacts", "risks"} else {} if field == "verification" else "") for field in cls._SUMMARY_FIELDS}

class SubagentBase:
    """Base class for all subagents. Each subagent runs in its own process
    and communicates via stdout/stdin using JSON lines.
    """
    def __init__(self, name: str, config: Dict[str, Any] = None):
        self.name = name
        self.config = config or {}
        self.process = None

    def start(self):
        """Start the subagent process using the configured entrypoint.
        Subclasses must set self.command.
        """
        if not hasattr(self, "command"):
            raise RuntimeError("Subagent command not defined")
        self.process = subprocess.Popen(
            self.command,
            cwd=self.config.get("working_dir", "."),
            stdin=subprocess.PIPE,
            stdout=subprocess.PIPE,
            stderr=subprocess.STDOUT,
            text=True,
        )
        # Simple handshake – send init payload
        init_msg = {"type": "init", "name": self.name, "config": self.config}
        self._send_json(init_msg)
        # Wait for ready response
        resp = self._read_json()
        if resp.get("status") != "ready":
            raise RuntimeError(f"Subagent {self.name} failed to start: {resp}")

    def _send_json(self, obj: Dict[str, Any]):
        line = json.dumps(obj) + "\n"
        self.process.stdin.write(line)
        self.process.stdin.flush()

    def _read_json(self) -> Dict[str, Any]:
        line = self.process.stdout.readline()
        return json.loads(line)

    def run_task(self, task: Dict[str, Any]) -> Dict[str, Any]:
        """Send a task dict to the subagent and wait for a result."""
        self._send_json({"type": "task", "payload": task})
        return self._read_json()

    def run_child_task(self, child_task: Dict[str, Any]) -> Dict[str, Any]:
        """Execute a validated child envelope and return the standard handoff."""
        result = self.run_task(HermesChildTaskAdapter.to_payload(child_task))
        return HermesChildTaskAdapter.to_summary(result)

    def stop(self):
        if self.process:
            self.process.terminate()
            self.process.wait()

# Pre‑defined subagents ------------------------------------------------------

class PlannerAgent(SubagentBase):
    command = ["python", "planner_agent.py"]

class ResearcherAgent(SubagentBase):
    command = ["python", "researcher_agent.py"]

class BuilderAgent(SubagentBase):
    command = ["python", "builder_agent.py"]

class ReviewerAgent(SubagentBase):
    command = ["python", "reviewer_agent.py"]

class CuratorAgent(SubagentBase):
    command = ["python", "curator_agent.py"]

class SecurityAgent(SubagentBase):
    command = ["python", "security_agent.py"]

class ReporterAgent(SubagentBase):
    command = ["python", "reporter_agent.py"]

# Simple registry that the Control Plane can import --------------------------
subagents_registry: Dict[str, Any] = {
    "planner": PlannerAgent,
    "researcher": ResearcherAgent,
    "builder": BuilderAgent,
    "reviewer": ReviewerAgent,
    "curator": CuratorAgent,
    "security": SecurityAgent,
    "reporter": ReporterAgent,
}

def create_subagent(role: str, name: str, config: Dict[str, Any] = None) -> SubagentBase:
    cls = subagents_registry.get(role)
    if not cls:
        raise ValueError(f"Unknown subagent role: {role}")
    return cls(name=name, config=config)
