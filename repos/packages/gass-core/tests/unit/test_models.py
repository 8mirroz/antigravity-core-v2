"""
Unit tests for GASS Core models, contracts and exceptions (TDD).

Written BEFORE implementation per plan Phase 1.
Covers: dataclasses, from_dict/to_dict roundtrips, validation, versioning, SourceTag, basic OrganizationDecision.
"""
from __future__ import annotations

import unittest
from datetime import datetime, timezone
from pathlib import Path

# These imports will fail until models.py + contracts.py + exceptions.py implemented
from gass_core.models import (
    SourceTag,
    GodotAsset,
    OrganizationDecision,
    GASSManifestEntry,
)
from gass_core.contracts import (
    DownloadInput,
    DownloadResult,
    OrganizeInput,
    OrganizeResult,
)
from gass_core.exceptions import (
    GASSBaseError,
    AssetDownloadError,
    DuplicateAssetError,
    UnsafeZipError,
    DryRunOnlyError,
)


class TestSourceTag(unittest.TestCase):
    def test_source_tag_minimal_and_full(self):
        tag = SourceTag(
            provider="godot_asset_lib",
            id="1234",
            url="https://godotengine.org/asset-library/asset/1234",
            author="ExampleDev",
            license="MIT",
            tier="Tier A",
            fetched_at=datetime.now(tz=timezone.utc).isoformat(),
        )
        d = tag.to_dict()
        self.assertEqual(d["provider"], "godot_asset_lib")
        self.assertEqual(d["tier"], "Tier A")

        restored = SourceTag.from_dict(d)
        self.assertEqual(restored.id, "1234")
        self.assertEqual(restored.tier, "Tier A")

    def test_source_tag_validation_bad_tier(self):
        with self.assertRaises(ValueError):
            SourceTag(
                provider="x",
                url="https://x",
                author="a",
                license="MIT",
                tier="Tier Z",  # invalid
            )


class TestGodotAsset(unittest.TestCase):
    def test_godot_asset_roundtrip(self):
        tag = SourceTag(
            provider="godot_asset_lib",
            id="42",
            url="https://example.com/asset/42",
            author="GodotUser",
            license="CC0",
            tier="Tier B",
        )
        asset = GodotAsset(
            id="42",
            title="Cool Addon",
            godot_version_compat="4.3",
            category="addon",
            download_url="https://github.com/.../archive/v1.0.zip",
            source=tag,
            version="1.0.0",
        )
        d = asset.to_dict()
        restored = GodotAsset.from_dict(d)
        self.assertEqual(restored.title, "Cool Addon")
        self.assertEqual(restored.source.tier, "Tier B")
        self.assertEqual(restored.version, "1.0.0")

    def test_godot_asset_requires_source(self):
        with self.assertRaises(ValueError):
            GodotAsset(id="1", title="x", godot_version_compat="4.2", category="addon", download_url="u", source=None)  # type: ignore


class TestOrganizationDecision(unittest.TestCase):
    def test_decision_dry_run_preview(self):
        decision = OrganizationDecision(
            target_root=Path("/tmp/gass-test"),
            relative_path="addons/cool-addon-v1.0.0",
            reason={"axis1": 0.95, "axis2": 0.8, "axis3": 0.7, "final": 0.85},
            conflicts=[],
            dry_run_preview=True,
            estimated_files=42,
        )
        d = decision.to_dict()
        self.assertTrue(d["dry_run_preview"])
        self.assertEqual(d["relative_path"], "addons/cool-addon-v1.0.0")

        restored = OrganizationDecision.from_dict(d)
        self.assertEqual(restored.estimated_files, 42)


class TestGASSManifestEntry(unittest.TestCase):
    def test_manifest_entry_serialization(self):
        entry = GASSManifestEntry(
            asset_id="42",
            slug="cool-addon",
            version="1.0.0",
            sha256="a" * 64,
            source_tag={"provider": "godot_asset_lib", "tier": "Tier A"},
            organized_path="addons/cool-addon-v1.0.0",
            organized_at=datetime.now(tz=timezone.utc).isoformat(),
            match3_scores={"axis1": 0.9},
        )
        d = entry.to_dict()
        restored = GASSManifestEntry.from_dict(d)
        self.assertEqual(restored.sha256, "a" * 64)


class TestContracts(unittest.TestCase):
    def test_download_input_output(self):
        inp = DownloadInput(asset_id="123", dry_run=True)
        self.assertTrue(inp.dry_run)

        out = DownloadResult(
            status="dry_run",
            asset_id="123",
            temp_path=None,
            sha256=None,
            metadata={"title": "X"},
        )
        self.assertEqual(out.status, "dry_run")

    def test_organize_contracts(self):
        inp = OrganizeInput(zip_path=Path("/tmp/x.zip"), dry_run=False)
        out = OrganizeResult(status="ok", decision=None, manifest_entry_id="e1")
        self.assertEqual(out.status, "ok")


class TestExceptions(unittest.TestCase):
    def test_base_error_code(self):
        err = GASSBaseError("test", code="TEST_CODE")
        self.assertEqual(err.code, "TEST_CODE")
        self.assertIn("TEST_CODE", str(err))

    def test_specific_errors(self):
        for cls in (AssetDownloadError, DuplicateAssetError, UnsafeZipError, DryRunOnlyError):
            e = cls("boom")
            self.assertTrue(hasattr(e, "code"))
            self.assertIsInstance(e, GASSBaseError)


if __name__ == "__main__":
    unittest.main()
