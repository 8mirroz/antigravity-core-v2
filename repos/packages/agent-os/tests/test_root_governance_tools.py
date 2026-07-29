from __future__ import annotations

import os
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[4]
ROOT_SCRIPTS = ROOT / "scripts"
if str(ROOT_SCRIPTS) not in sys.path:
    sys.path.insert(0, str(ROOT_SCRIPTS))

import role_contract_checker


class TestRoleContractCheckerRepoRootHandling(unittest.TestCase):
    def test_missing_contracts_dir_is_not_green(self) -> None:
        result = role_contract_checker.check_all_contracts(ROOT / "configs" / "orchestrator" / "missing-role-contracts")
        self.assertFalse(result.all_valid)
        self.assertGreater(len(result.missing_targets), 0)


if __name__ == "__main__":
    unittest.main()
