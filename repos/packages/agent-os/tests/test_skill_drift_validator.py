from __future__ import annotations

import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[4]
SRC = ROOT / "repos/packages/agent-os/src"
if str(SRC) not in sys.path:
    sys.path.insert(0, str(SRC))

from agent_os.skill_drift_validator import repo_root


class SkillDriftValidatorTests(unittest.TestCase):
    def test_repo_root_is_workspace_root(self) -> None:
        self.assertEqual(repo_root(), ROOT)
