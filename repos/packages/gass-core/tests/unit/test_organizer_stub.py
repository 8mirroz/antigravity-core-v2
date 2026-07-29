"""
TDD stub test for basic FolderOrganizer + Match3Policy (Phase 1).

Full smart match-3 logic + apply in Phase 3. Here we validate interface, basic decision, dry-run, and integration with sanitize + registry concepts.
"""
from __future__ import annotations

import tempfile
import unittest
from pathlib import Path

from gass_core.organizer import FolderOrganizer, Match3Policy
from gass_core.models import GodotAsset, SourceTag, OrganizationDecision


class TestOrganizerStub(unittest.TestCase):
    def test_basic_plan_is_deterministic_and_non_mutating(self):
        with tempfile.TemporaryDirectory() as tmp:
            lib = Path(tmp) / "library"
            org = FolderOrganizer(library_root=lib)

            tag = SourceTag(provider="test", url="u", author="a", license="MIT", tier="Tier C")
            asset = GodotAsset(
                id="stub1",
                title="My Cool Addon",
                godot_version_compat="4.3",
                category="addon",
                download_url="https://example.zip",
                source=tag,
                version="2.1.0",
            )

            # Simulate zip path (we don't extract in stub)
            fake_zip = Path(tmp) / "fake.zip"
            fake_zip.write_bytes(b"PKfake")

            decision: OrganizationDecision = org.plan_placement(fake_zip, asset)
            repeated = org.plan_placement(fake_zip, asset)

            self.assertTrue(decision.dry_run_preview)
            self.assertIn("addons", decision.relative_path)
            self.assertIn("my_cool_addon", decision.relative_path)  # sanitized
            self.assertIn("v2_1_0", decision.relative_path)  # version dots -> _ for folder safety
            self.assertGreater(decision.reason.get("final", 0), 0.5)
            self.assertEqual(decision.to_dict(), repeated.to_dict())
            self.assertFalse(lib.exists())

    def test_phase_zero_exposes_no_mutating_apply_api(self):
        self.assertFalse(hasattr(FolderOrganizer, "apply"))

    def test_policy_default(self):
        policy = Match3Policy()
        self.assertTrue(hasattr(policy, "score"))
