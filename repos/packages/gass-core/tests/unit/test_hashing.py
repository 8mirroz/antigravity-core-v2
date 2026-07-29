"""
TDD tests for gass_core.utils.hashing (written first).

Adapted from proven agent-os active_set_lib.py patterns (sha256_file, sha256_tree).
Must be deterministic, exclude pyc/__pycache__, support both files and zips.
"""
from __future__ import annotations

import tempfile
import unittest
from pathlib import Path

from gass_core.utils.hashing import (
    sha256_bytes,
    sha256_file,
    sha256_tree,
    sha256_zip_contents,
)


class TestHashingDeterminism(unittest.TestCase):
    def test_sha256_bytes_stable(self):
        h1 = sha256_bytes(b"hello gass")
        h2 = sha256_bytes(b"hello gass")
        self.assertEqual(h1, h2)
        self.assertEqual(len(h1), 64)

    def test_sha256_file_and_tree(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            f1 = root / "a.txt"
            f1.write_text("content for dedup test\n", encoding="utf-8")

            sub = root / "subdir"
            sub.mkdir()
            f2 = sub / "b.gd"
            f2.write_text("extends Node\n", encoding="utf-8")

            # pyc and cache must be ignored
            pyc = root / "__pycache__" / "x.cpython-312.pyc"
            pyc.parent.mkdir(parents=True)
            pyc.write_bytes(b"fake")

            h_file = sha256_file(f1)
            self.assertEqual(len(h_file), 64)

            tree_hash = sha256_tree(root)
            self.assertEqual(len(tree_hash), 64)

            # Must be stable
            self.assertEqual(sha256_tree(root), tree_hash)

    def test_sha256_zip_deterministic(self):
        # For MVP we test the API exists and is stable on same bytes
        data = b"PK\x03\x04fakezipcontentforhash"
        h1 = sha256_zip_contents(data)
        h2 = sha256_zip_contents(data)
        self.assertEqual(h1, h2)
        self.assertEqual(len(h1), 64)
