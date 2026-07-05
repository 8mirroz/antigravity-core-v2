import subprocess
import json
from typing import Dict, Any, List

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
