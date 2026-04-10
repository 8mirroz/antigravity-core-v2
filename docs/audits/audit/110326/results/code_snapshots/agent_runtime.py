from __future__ import annotations

import time
from dataclasses import asdict

from .contracts import AgentInput, AgentOutput
from .observability import emit_event


class AgentRuntime:
    """Minimal orchestrator runtime adapter for contract validation."""

    def run(self, agent_input: AgentInput) -> AgentOutput:
        start_ms = int(time.time() * 1000)
        emit_event(
            "agent_run_started",
            {
                "component": "agent",
                "run_id": agent_input.run_id,
                "status": "ok",
                "message": "AgentRuntime MVP run started",
                "objective": agent_input.objective,
                "route_decision": agent_input.route_decision,
            },
        )

        output = AgentOutput(
            status="completed",
            diff_summary="No repository mutations were performed by AgentRuntime MVP.",
            test_report={"status": "not-run", "details": "Use integration scripts for verification."},
            artifacts=[],
            next_action="Execute CodeEditor.apply with explicit target files and verify commands.",
        )

        # Emit verification_result even when verification is not-run
        emit_event(
            "verification_result",
            {
                "run_id": agent_input.run_id,
                "component": "verifier",
                "status": "ok",
                "duration_ms": 0,
                "message": "Verification not executed in MVP runtime",
                "data": {
                    "verification_status": "not-run",
                    "reason": "AgentRuntime MVP does not execute verification commands",
                    "hallucination": {
                        "unsupported_claims": 0,
                        "total_claims": 0,
                        "hallucination_rate": None,
                        "judge": "not-run",
                    },
                },
            },
        )

        duration_ms = int(time.time() * 1000) - start_ms
        emit_event(
            "agent_run_completed",
            {
                "component": "agent",
                "run_id": agent_input.run_id,
                "status": output.status,
                "duration_ms": duration_ms,
                "message": "AgentRuntime MVP run completed",
                "data": {"artifacts_count": len(output.artifacts)},
            },
        )
        return output

    @staticmethod
    def to_json(agent_output: AgentOutput) -> str:
        import json

        return json.dumps(asdict(agent_output), ensure_ascii=False, indent=2)
