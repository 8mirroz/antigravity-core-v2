from __future__ import annotations

import importlib.util
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[4]
MODULE_PATH = ROOT / "scripts/validation/validate_release_readiness.py"
SPEC = importlib.util.spec_from_file_location("release_readiness", MODULE_PATH)
assert SPEC and SPEC.loader
release_readiness = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(release_readiness)


class ReleaseReadinessTests(unittest.TestCase):
    def test_broken_outputs_link_falls_back_to_reports(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "outputs").symlink_to(root / "missing-target")
            destination, warning = release_readiness.resolve_verdict_output_dir(str(root))
            self.assertEqual(Path(destination), root / "reports/release-readiness")
            self.assertIn("not a usable directory", warning or "")

    def test_real_outputs_directory_is_used(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "outputs").mkdir()
            destination, warning = release_readiness.resolve_verdict_output_dir(str(root))
            self.assertEqual(Path(destination), root / "outputs")
            self.assertIsNone(warning)
