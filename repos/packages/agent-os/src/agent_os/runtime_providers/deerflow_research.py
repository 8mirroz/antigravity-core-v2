from __future__ import annotations

import os
from pathlib import Path

from ..contracts import AgentInput, AgentOutput
from ..exceptions import RuntimeProviderUnavailableError
from ..security_policy import SecurityPolicy
from .base import RuntimeProvider


class DeerflowResearchRuntimeProvider(RuntimeProvider):
    """Feature-gated DeerFlow boundary for a separately operated staging worker.

    This provider deliberately has no local shell, filesystem, Git, or HTTP
    execution path. Enabling it only permits the runtime to validate a staging
    route; a reviewed staging adapter must be supplied before it can dispatch.
    """

    name = "deerflow_research"

    def run(
        self,
        agent_input: AgentInput,
        *,
        repo_root: Path,
        runtime_profile: str | None = None,
    ) -> AgentOutput:
        if (os.getenv("ENABLE_DEERFLOW_RESEARCH") or "").strip().lower() not in {"1", "true", "yes", "on"}:
            raise RuntimeProviderUnavailableError("DeerFlow research provider is disabled by ENABLE_DEERFLOW_RESEARCH")

        route = agent_input.route_decision if isinstance(agent_input.route_decision, dict) else {}
        profile_data = route.get("runtime_profile_data") if isinstance(route.get("runtime_profile_data"), dict) else {}
        security = SecurityPolicy(repo_root).validate_runtime_profile(runtime_profile, profile_data, provider_name=self.name)
        if not security.allowed:
            raise RuntimeProviderUnavailableError("; ".join(security.issues))
        if not (os.getenv("DEERFLOW_RESEARCH_ENDPOINT") or "").strip():
            raise RuntimeProviderUnavailableError("DeerFlow research provider requires a reviewed staging endpoint")

        return AgentOutput(
            status="blocked",
            diff_summary="DeerFlow staging endpoint is configured but no reviewed transport adapter is installed.",
            test_report={"status": "not-run", "details": "The provider intentionally has no local or direct network executor."},
            artifacts=[],
            next_action="Deploy and approve a staging-only DeerFlow transport adapter before enabling dispatch.",
            meta={
                "runtime_provider": self.name,
                "security_boundary": "read_only_research",
                "required_handoff_artifacts": ["sources", "comparison", "recommendation"],
            },
        )
