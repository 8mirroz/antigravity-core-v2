from __future__ import annotations

import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[4]
SRC = ROOT / "repos/packages/agent-os/src"
if str(SRC) not in sys.path:
    sys.path.insert(0, str(SRC))

from agent_os.arbitration_engine import ArbitrationEngine
from agent_os.routing_vector import RoutingVector


class TestArbitrationEngine(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.engine = ArbitrationEngine(ROOT)

    def test_docs_intent_uses_fast_lane_for_low_risk_work(self):
        intent_profile = RoutingVector.from_intent(ROOT, "docs").to_dict()
        decision = self.engine.resolve_decision(
            intent_profile,
            {
                "intent_class": "docs",
                "reversibility": 0.1,
                "task_complexity": 0.1,
                "uncertainty": 0.1,
                "known_pattern_match": 0.9,
            },
        )

        self.assertEqual(decision["lane"], "fast")
        self.assertEqual(decision["escalation_path"], ["fast", "quality"])

    def test_refactor_defaults_to_quality_lane(self):
        intent_profile = RoutingVector.from_intent(ROOT, "refactor").to_dict()
        decision = self.engine.resolve_decision(
            intent_profile,
            {
                "intent_class": "refactor",
                "ambiguity": 0.35,
                "task_complexity": 0.35,
            },
        )

        self.assertEqual(decision["lane"], "quality")
        self.assertEqual(decision["reason"], "default_quality_lane")

    def test_high_risk_routes_to_swarm(self):
        intent_profile = RoutingVector.from_intent(ROOT, "feat").to_dict()
        decision = self.engine.resolve_decision(
            intent_profile,
            {
                "intent_class": "feat",
                "blast_radius": 0.9,
                "uncertainty": 0.8,
            },
        )

        self.assertEqual(decision["lane"], "swarm")
        self.assertEqual(decision["reason"], "rule_high_risk_escalation")
        self.assertEqual(decision["escalation_path"], ["quality", "swarm"])


if __name__ == "__main__":
    unittest.main()
