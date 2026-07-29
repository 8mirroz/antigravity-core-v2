from __future__ import annotations

import importlib.util
import unittest
from pathlib import Path


MODULE_PATH = Path(__file__).with_name("subagent_manager.py")
SPEC = importlib.util.spec_from_file_location("hermes_subagent_manager", MODULE_PATH)
assert SPEC and SPEC.loader
MODULE = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(MODULE)
HermesChildTaskAdapter = MODULE.HermesChildTaskAdapter


class TestHermesChildTaskAdapter(unittest.TestCase):
    def test_accepts_isolated_worker_contract(self) -> None:
        payload = HermesChildTaskAdapter.to_payload(
            {
                "child_id": "child-1",
                "parent_run_id": "parent-1",
                "role": "builder",
                "mode": "worker",
                "objective": "implement safely",
                "depth": 1,
                "workspace_policy": "isolated_worktree",
                "tool_allowlist": ["workspace_write"],
            }
        )
        self.assertEqual(payload["type"], "child_task")
        self.assertEqual(payload["payload"]["child_id"], "child-1")

    def test_rejects_nested_or_shared_worker_contract(self) -> None:
        base = {"child_id": "child-1", "parent_run_id": "parent-1", "role": "builder", "mode": "worker", "objective": "x"}
        with self.assertRaisesRegex(ValueError, "max_depth=1"):
            HermesChildTaskAdapter.to_payload({**base, "depth": 2, "workspace_policy": "isolated_worktree"})
        with self.assertRaisesRegex(ValueError, "isolated_worktree"):
            HermesChildTaskAdapter.to_payload({**base, "depth": 1, "workspace_policy": "shared"})


if __name__ == "__main__":
    unittest.main()
