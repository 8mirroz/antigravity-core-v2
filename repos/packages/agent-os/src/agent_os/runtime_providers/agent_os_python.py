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
        _ = runtime_profile
        start_ms = int(time.time() * 1000)
        route_decision = agent_input.route_decision if isinstance(agent_input.route_decision, dict) else {}

        output = AgentOutput(
            status="completed",
            diff_summary="agent_os_python accepted run context (legacy in-process provider).",
            test_report={"status": "not-run", "details": "No execution backend configured for this profile."},
            artifacts=[],
            next_action="Select a concrete runtime profile/provider to execute task mutations.",
            response_text=None,
            meta={
                "runtime_provider": self.name,
                "route_intent": route_decision.get("intent"),
                "route_complexity": route_decision.get("complexity"),
            },
        )

        duration_ms = int(time.time() * 1000) - start_ms
        emit_event(
            "runtime_provider_completed",
            {
                "run_id": agent_input.run_id,
                "provider": self.name,
                "duration_ms": duration_ms,
                "status": output.status,
            },
        )
        return output
