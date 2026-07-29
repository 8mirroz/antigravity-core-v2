from __future__ import annotations

from pathlib import Path

import pytest

from agent_os.contracts import AgentInput
from agent_os.exceptions import RuntimeProviderUnavailableError
from agent_os.runtime_registry import RuntimeRegistry
from agent_os.runtime_providers.deerflow_research import DeerflowResearchRuntimeProvider


ROOT = Path(__file__).resolve().parents[4]


def test_deerflow_provider_is_disabled_without_feature_flag() -> None:
    registry = RuntimeRegistry(ROOT)

    assert registry.is_registered("deerflow_research") is True
    assert registry.is_enabled("deerflow_research") is False
    assert registry.is_available("deerflow_research") is False


def test_deerflow_research_contract_disables_scheduling_and_limits_iterations() -> None:
    registry = RuntimeRegistry(ROOT)

    provider = registry.runtime_config["providers"]["deerflow_research"]
    profile = registry.runtime_profiles["profiles"]["research-readonly"]

    assert provider["background_jobs_supported"] is False
    assert provider["supported_channels"] == ["cli"]
    assert provider["max_chain_length"] == 1
    assert provider["max_iterations"] == 1
    assert profile["channel"] == "cli"
    assert profile["mcp_profiles"] == ["data-scraping"]
    assert "scheduler_profile" not in profile


def test_deerflow_provider_refuses_execution_without_staging_endpoint(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("ENABLE_DEERFLOW_RESEARCH", "true")
    monkeypatch.delenv("DEERFLOW_RESEARCH_ENDPOINT", raising=False)
    provider = DeerflowResearchRuntimeProvider()
    agent_input = AgentInput(
        run_id="research-1",
        objective="compare public documentation",
        plan_steps=[],
        route_decision={
            "runtime_profile_data": {
                "workspace_scope": "read_only",
                "channel": "cli",
                "tool_allowlist": ["memory_read", "research_web_read"],
                "mcp_profiles": ["data-scraping"],
                "network_policy": "research-web-readonly",
            }
        },
    )

    with pytest.raises(RuntimeProviderUnavailableError, match="staging endpoint"):
        provider.run(agent_input, repo_root=ROOT, runtime_profile="research-readonly")


def test_research_child_policy_never_expands_parent_capabilities() -> None:
    from agent_os.child_runtime import ChildRuntime, ChildTaskSpec

    policy = ChildRuntime(ROOT).resolve_policy(
        ChildTaskSpec(
            child_id="child-research",
            parent_run_id="parent",
            stage_id="plan",
            role="researcher",
            mode="explore",
            objective="research",
            context_packet={},
            parent_tool_allowlist=["memory_read", "research_web_read", "workspace_write"],
            parent_mcp_profiles=["data-scraping", "swarm"],
            depth=1,
        )
    )

    assert policy.tool_allowlist == ["memory_read", "research_web_read"]
    assert policy.mcp_profiles == ["data-scraping"]
    assert policy.workspace_policy == "read_only"
