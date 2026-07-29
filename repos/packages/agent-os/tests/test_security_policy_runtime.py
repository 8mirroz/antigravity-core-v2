from __future__ import annotations

import os
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[4]
SRC = ROOT / "repos/packages/agent-os/src"
if str(SRC) not in os.sys.path:
    os.sys.path.insert(0, str(SRC))

from agent_os.security_policy import SecurityPolicy


class TestSecurityPolicyRuntime(unittest.TestCase):
    def test_rejects_unsafe_stdio_profile_for_claw_code(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            repo = Path(td)
            policy = SecurityPolicy(repo)
            decision = policy.validate_runtime_profile(
                "zera-edge-local",
                {"channel": "edge", "execution_mode": "stdio_json"},
                provider_name="claw_code",
            )
            self.assertFalse(decision.allowed)
            self.assertGreaterEqual(len(decision.issues), 3)

    def test_accepts_profile_with_allowlist_scope_and_network(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            repo = Path(td)
            cfg = repo / "configs/tooling"
            cfg.mkdir(parents=True, exist_ok=True)
            (cfg / "tool_execution_policy.yaml").write_text(
                "\n".join(
                    [
                        "allowed_tools:",
                        "  memory_read: read_only",
                        "  goal_stack: workspace_only",
                    ]
                )
                + "\n",
                encoding="utf-8",
            )
            (cfg / "network_policy.yaml").write_text(
                "\n".join(
                    [
                        "policies:",
                        "  local-dev-restricted:",
                        "    mode: allowlist",
                        "    allow_hosts:",
                        "      - localhost",
                    ]
                )
                + "\n",
                encoding="utf-8",
            )
            policy = SecurityPolicy(repo)
            decision = policy.validate_runtime_profile(
                "zera-edge-local",
                {
                    "channel": "edge",
                    "execution_mode": "stdio_json",
                    "workspace_scope": "workspace_only",
                    "tool_allowlist": ["memory_read", "goal_stack"],
                    "network_policy": "local-dev-restricted",
                    "budget_profile": "zera-standard",
                },
                provider_name="claw_code",
            )
            self.assertTrue(decision.allowed)

    def test_rejects_scheduled_or_broadened_deerflow_research_profile(self) -> None:
        decision = SecurityPolicy(ROOT).validate_runtime_profile(
            "research-readonly",
            {
                "channel": "background",
                "workspace_scope": "read_only",
                "tool_allowlist": ["memory_read", "research_web_read"],
                "mcp_profiles": ["data-scraping", "knowledge"],
                "network_policy": "research-web-readonly",
            },
            provider_name="deerflow_research",
        )

        self.assertFalse(decision.allowed)
        self.assertTrue(any("data-scraping" in issue for issue in decision.issues))
        self.assertTrue(any("background scheduling" in issue for issue in decision.issues))


if __name__ == "__main__":
    unittest.main()
