from __future__ import annotations

import time
from pathlib import Path

from ..contracts import AgentInput, AgentOutput
from ..observability import emit_event
from .base import RuntimeProvider


class AgentOsPythonRuntimeProvider(RuntimeProvider):
    """Current in-process Python runtime behavior (legacy-compatible)."""

    name = "agent_os_python"

    def run(
        self,
        agent_input: AgentInput,
        *,
        repo_root: Path,
        runtime_profile: str | None = None,
    ) -> AgentOutput:
        _ = repo_root
        start_ms = int(time.time() * 1000)
        route_decision = agent_input.route_decision if isinstance(agent_input.route_decision, dict) else {}

        duration_ms = int(time.time() * 1000) - start_ms
        return output
        return output

