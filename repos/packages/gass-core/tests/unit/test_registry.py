"""
TDD test for GASSRegistry (local manifest-based, dedup, versioning).

Written first. Uses real tmp dirs (no network). Inspired by wiki_core + active_set publish manifests.
"""
from __future__ import annotations

import tempfile
import unittest
from pathlib import Path

from gass_core.registry import GASSRegistry
from gass_core.models import GASSManifestEntry


class TestGASSRegistry(unittest.TestCase):
    def test_register_and_find_by_hash(self):
        with tempfile.TemporaryDirectory() as tmp:
            lib_root = Path(tmp)
            reg = GASSRegistry(lib_root)

            entry = GASSManifestEntry(
                asset_id="99",
                slug="test-addon",
                version="0.5.0",
                sha256="deadbeef" * 8,
                source_tag={"provider": "test", "tier": "Tier C"},
                organized_path="addons/test-addon-v0.5.0",
                organized_at="2026-05-30T00:00:00+00:00",
            )

            reg.register(entry)

            found = reg.find_by_hash("deadbeef" * 8)
            self.assertIsNotNone(found)
            self.assertEqual(found["slug"], "test-addon")  # type: ignore

            # Duplicate detection
            dup = reg.find_duplicates({"sha256": "deadbeef" * 8})
            self.assertTrue(len(dup) >= 1)

    def test_list_versions_and_manifest_persistence(self):
        with tempfile.TemporaryDirectory() as tmp:
            lib_root = Path(tmp)
            reg = GASSRegistry(lib_root)

            e1 = GASSManifestEntry("1", "foo", "1.0", "a" * 64, {"p": "x"}, "addons/foo-v1.0", "t1")
            e2 = GASSManifestEntry("1", "foo", "1.1", "b" * 64, {"p": "x"}, "addons/foo-v1.1", "t2")

            reg.register(e1)
            reg.register(e2)

            versions = reg.list_versions("foo")
            self.assertIn("1.0", versions)
            self.assertIn("1.1", versions)

            # New instance must see persisted data
            reg2 = GASSRegistry(lib_root)
            self.assertEqual(len(reg2.list_versions("foo")), 2)
