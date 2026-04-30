from __future__ import annotations

import os
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[4]
SRC = ROOT / "repos/packages/agent-os/src"
if str(SRC) not in os.sys.path:
    os.sys.path.insert(0, str(SRC))

from agent_os.exceptions import BudgetExceededError
from agent_os.model_router import ModelRouter, UnifiedRouter


class TestModelRouter(unittest.TestCase):
    def setUp(self) -> None:
        self.router = ModelRouter(repo_root=ROOT)
        self.unified_router = UnifiedRouter(repo_root=ROOT)

    def test_routes_match_matrix(self) -> None:
        out = self.unified_router.route("T1", "C2")
        self.assertEqual(out["model_tier"], "worker")
        self.assertIn("primary_model", out)
        self.assertEqual(out["routing_source"], "v4")
        self.assertIn("orchestration_path", out)
        self.assertIn("telemetry", out)
        self.assertIn("max_total_tokens", out["telemetry"])

    def test_fast_tiers_use_light_budgets_and_local_first_models(self) -> None:
        c1 = self.unified_router.route("T1", "C1")
        self.assertEqual(c1["max_tools"], 5)
        self.assertEqual(c1["primary_model"], "google/gemini-2.0-flash-001")
        self.assertEqual(c1["telemetry"]["max_total_tokens"], 4000)
        self.assertEqual(c1["telemetry"]["max_cost_usd"], 0.02)

        # C2 in router.yaml has max_tools: 15
        c2 = self.unified_router.route("T3", "C2")
        self.assertEqual(c2["max_tools"], 15)
        self.assertEqual(c2["primary_model"], "openrouter/qwen/qwen2.5-coder-32b-instruct")
        self.assertEqual(c2["telemetry"]["max_total_tokens"], 8000)
        self.assertEqual(c2["telemetry"]["max_cost_usd"], 0.05)

    def test_budget_guard_blocks_excess(self) -> None:
        with self.assertRaises(BudgetExceededError):
            self.unified_router.route("T3", context={"token_budget": 1, "cost_budget": 0.00001})

if __name__ == "__main__":
    unittest.main()
