from __future__ import annotations

import json
import os
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[4]
SCRIPTS = ROOT / "repos/packages/agent-os/scripts"
if str(SCRIPTS) not in sys.path:
    sys.path.insert(0, str(SCRIPTS))

import swarmctl


class TestSwarmctlRuntimeRouting(unittest.TestCase):
    def _write_json(self, path: Path, payload: dict) -> None:
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(json.dumps(payload, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    def test_resolve_route_context_sets_runtime_fields(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            repo = Path(td)
            self._write_json(
                repo / "configs/tooling/model_providers.json",
                {
                    "provider_topology": "hybrid",
                    "budgets": {
                        "per_complexity": {
                            "C1": {"max_total_tokens": 2000, "max_cost_usd": 0.05, "max_input_tokens": 1024, "max_output_tokens": 512},
                            "C2": {"max_total_tokens": 4000, "max_cost_usd": 0.1, "max_input_tokens": 2048, "max_output_tokens": 1024},
                            "C3": {"max_total_tokens": 8000, "max_cost_usd": 0.2, "max_input_tokens": 4096, "max_output_tokens": 2048},
                            "C4": {"max_total_tokens": 12000, "max_cost_usd": 0.4, "max_input_tokens": 6144, "max_output_tokens": 3072},
                            "C5": {"max_total_tokens": 16000, "max_cost_usd": 0.8, "max_input_tokens": 8192, "max_output_tokens": 4096}
                        }
                    },
                    "tiers": {
                        "free": {"gateway_models": ["google/gemini-2.0-flash-exp:free"], "direct_models": [], "aliases": {}},
                        "quality": {"gateway_models": ["openrouter/openai/gpt-4o-mini"], "direct_models": [], "aliases": {}},
                        "reasoning": {"gateway_models": ["openrouter/anthropic/claude-3.7-sonnet"], "direct_models": [], "aliases": {}},
                        "light": {"gateway_models": ["google/gemini-2.0-flash-exp:free"], "direct_models": [], "aliases": {}}
                    }
                },
            )
            self._write_json(
                repo / "configs/tooling/mcp_profiles.json",
                {"default_profile": "core", "profiles": {"core": {}}, "routing": []},
            )
            self._write_json(
                repo / "configs/tooling/runtime_providers.json",
                {
                    "default_provider": "agent_os_python",
                    "providers": {
                        "agent_os_python": {"enabled": True, "fallback_chain": []},
                        "zeroclaw": {
                            "enabled": False,
                            "env_flag": "ENABLE_ZEROCLAW_ADAPTER",
                            "fallback_chain": ["agent_os_python"],
                            "capabilities": ["background_jobs"],
                            "autonomy_level": "bounded_initiative",
                            "background_jobs_supported": True,
                            "approval_gates": ["external"],
                            "resource_limits": {"timeout_seconds": 15},
                            "network_policy": "profile_defined",
                            "max_chain_length": 4,
                            "max_cost_usd_per_run": 0.02,
                            "stop_conditions": ["user_stop", "loop_stop"],
                        },
                    },
                    "routing_overrides": [
                        {"task_type": ["T7"], "complexity": ["C1", "C2", "C3", "C4", "C5"], "provider": "zeroclaw", "profile": "zera-telegram-prod"}
                    ],
                },
            )
            self._write_json(
                repo / "configs/tooling/zeroclaw_profiles.json",
                {
                    "profiles": {
                        "zera-telegram-prod": {
                            "channel": "telegram",
                            "persona_id": "zera-v1",
                            "memory_policy": "companion-curated-v1",
                            "autonomy_mode": "bounded_initiative",
                            "approval_policy": "zera-standard",
                            "background_profile": "zera-companion",
                            "scheduler_profile": "telegram-edge",
                            "persona_version": "zera-v1",
                            "operator_visibility": "approval_summary",
                            "cost_budget_usd": 0.02,
                            "max_actions": 4,
                            "proof_required": True,
                        }
                    }
                },
            )

            ctx = swarmctl.resolve_route_context(
                repo,
                task_type="T7",
                complexity="C2",
                token_budget=2000,
                cost_budget=0.05,
                source_tier="Tier B",
                requests_capability_promotion=False,
            )

            route = ctx["route"]
            self.assertEqual(route["runtime_provider"], "agent_os_python")
            self.assertEqual(route["runtime_profile"], "zera-telegram-prod")
            self.assertEqual(route["channel"], "telegram")
            self.assertEqual(route["persona_id"], "zera-v1")
            self.assertEqual(route["autonomy_mode"], "bounded_initiative")
            self.assertEqual(route["approval_policy"], "zera-standard")
            self.assertEqual(route["background_profile"], "zera-companion")
            self.assertEqual(route["scheduler_profile"], "telegram-edge")
            self.assertEqual(route["persona_version"], "zera-v1")
            self.assertEqual(route["operator_visibility"], "approval_summary")
            self.assertEqual(route["cost_budget_usd"], 0.02)
            self.assertEqual(route["max_actions"], 4)
            self.assertTrue(route["proof_required"])
            self.assertEqual(route["source_tier"], "Tier B")
            self.assertFalse(route["requests_capability_promotion"])
            self.assertFalse(route["source_tier_policy"]["blocked"])

    def test_resolve_route_context_degrades_cli_qwen_when_binary_missing(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            repo = Path(td)
            self._write_json(
                repo / "configs/tooling/model_providers.json",
                {
                    "provider_topology": "hybrid",
                    "transport_routing": {
                        "default": "gateway-first",
                        "channel_overrides": {
                            "cli_qwen": "direct-only",
                            "api_router": "gateway-first",
                        },
                    },
                    "budgets": {"per_complexity": {"C1": {"max_total_tokens": 1000, "max_cost_usd": 0.05}}},
                    "tiers": {"free": {"gateway_models": ["openrouter/qwen/qwen3.6-plus:free"], "direct_models": ["qwen/qwen3.6-plus:free"]}},
                },
            )
            self._write_json(
                repo / "configs/tooling/mcp_profiles.json",
                {"default_profile": "core", "profiles": {"core": {}}, "routing": []},
            )
            self._write_json(
                repo / "configs/tooling/runtime_providers.json",
                {"default_provider": "agent_os_python", "providers": {"agent_os_python": {"enabled": True}}},
            )
            (repo / "configs/orchestrator").mkdir(parents=True, exist_ok=True)
            (repo / "configs/orchestrator/router.yaml").write_text(
                "\n".join(
                    [
                        "routing:",
                        "  tiers:",
                        "    C1:",
                        "      name: Trivial",
                        "      path: Fast Path",
                    ]
                ),
                encoding="utf-8",
            )
            (repo / "configs/orchestrator/models.yaml").write_text("models: {}\n", encoding="utf-8")

            with patch.object(swarmctl.shutil, "which", return_value=None):
                ctx = swarmctl.resolve_route_context(
                    repo,
                    task_type="T1",
                    complexity="C1",
                    token_budget=1000,
                    cost_budget=0.05,
                    execution_channel="cli_qwen",
                )

            route = ctx["route"]
            self.assertEqual(route.get("execution_channel_effective"), "api_router")
            self.assertEqual(route.get("execution_channel_requested"), "cli_qwen")
            self.assertEqual(route.get("execution_channel_degraded_reason"), "qwen_cli_unavailable")

    def test_resolve_route_context_respects_mcp_profile_feature_flag(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            repo = Path(td)
            self._write_json(
                repo / "configs/tooling/model_providers.json",
                {
                    "provider_topology": "hybrid",
                    "budgets": {"per_complexity": {"C3": {"max_total_tokens": 8000, "max_cost_usd": 0.2}}},
                    "tiers": {"quality": {"gateway_models": ["openrouter/openai/gpt-4o-mini"], "direct_models": [], "aliases": {}}},
                },
            )
            self._write_json(
                repo / "configs/tooling/mcp_profiles.json",
                {
                    "default_profile": "core",
                    "profiles": {
                        "core": {},
                        "lsp-code": {"feature_flag": "ENABLE_LSP_BRIDGE"},
                    },
                    "routing": [{"task_type": ["T2"], "complexity": ["C4"], "profile": "lsp-code"}],
                },
            )
            self._write_json(
                repo / "configs/tooling/runtime_providers.json",
                {"default_provider": "agent_os_python", "providers": {"agent_os_python": {"enabled": True}}},
            )
            (repo / "configs/orchestrator").mkdir(parents=True, exist_ok=True)
            (repo / "configs/orchestrator/router.yaml").write_text(
                "routing:\n  tiers:\n    C4:\n      name: Deep\n      path: Swarm Path\n",
                encoding="utf-8",
            )
            (repo / "configs/orchestrator/models.yaml").write_text("models: {}\n", encoding="utf-8")

            try:
                os.environ.pop("ENABLE_LSP_BRIDGE", None)
                ctx_disabled = swarmctl.resolve_route_context(repo, task_type="T2", complexity="C4", token_budget=8000, cost_budget=0.2)
                self.assertEqual(ctx_disabled["mcp_profile"], "core")

                os.environ["ENABLE_LSP_BRIDGE"] = "true"
                ctx_enabled = swarmctl.resolve_route_context(repo, task_type="T2", complexity="C4", token_budget=8000, cost_budget=0.2)
                self.assertEqual(ctx_enabled["mcp_profile"], "lsp-code")
            finally:
                os.environ.pop("ENABLE_LSP_BRIDGE", None)


if __name__ == "__main__":
    unittest.main()
