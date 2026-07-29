import hashlib
import json
import subprocess
import tempfile
import unittest
from pathlib import Path


from scripts.validation.vendor_sources import (
    VendorVerificationError,
    load_lock,
    verify_source,
)


class VendorSourcesTests(unittest.TestCase):
    def test_load_lock_rejects_missing_required_source(self) -> None:
        with tempfile.TemporaryDirectory() as temp_dir:
            lock_path = Path(temp_dir) / "vendor-sources.lock.json"
            lock_path.write_text(json.dumps({"schema_version": "vendor-sources/v1", "sources": []}))

            with self.assertRaisesRegex(VendorVerificationError, "missing required sources"):
                load_lock(lock_path)

    def test_verify_source_fails_when_cache_is_missing(self) -> None:
        with tempfile.TemporaryDirectory() as temp_dir:
            source = {
                "id": "three",
                "repository": "https://github.com/mrdoob/three.js.git",
                "commit": "a" * 40,
                "license_path": "LICENSE",
                "license_sha256": "b" * 64,
            }

            with self.assertRaisesRegex(VendorVerificationError, "missing"):
                verify_source(source, Path(temp_dir))

    def test_verify_source_requires_exact_commit_clean_tree_and_license_hash(self) -> None:
        with tempfile.TemporaryDirectory() as temp_dir:
            cache_root = Path(temp_dir)
            source_path = cache_root / "three"
            source_path.mkdir()
            subprocess.run(["git", "init", "-q", str(source_path)], check=True)
            subprocess.run(["git", "-C", str(source_path), "config", "user.email", "test@example.com"], check=True)
            subprocess.run(["git", "-C", str(source_path), "config", "user.name", "Test"], check=True)
            license_text = "MIT test license\n"
            (source_path / "LICENSE").write_text(license_text)
            subprocess.run(["git", "-C", str(source_path), "add", "LICENSE"], check=True)
            subprocess.run(["git", "-C", str(source_path), "commit", "-qm", "fixture"], check=True)
            commit = subprocess.check_output(
                ["git", "-C", str(source_path), "rev-parse", "HEAD"], text=True
            ).strip()
            subprocess.run(
                ["git", "-C", str(source_path), "remote", "add", "origin", "https://github.com/mrdoob/three.js.git"],
                check=True,
            )
            source = {
                "id": "three",
                "repository": "https://github.com/mrdoob/three.js.git",
                "commit": commit,
                "license_path": "LICENSE",
                "license_sha256": hashlib.sha256(license_text.encode()).hexdigest(),
            }

            verify_source(source, cache_root)

            (source_path / "LICENSE").write_text("altered\n")
            with self.assertRaisesRegex(VendorVerificationError, "working tree"):
                verify_source(source, cache_root)

    def test_verify_source_rejects_a_checkout_with_the_wrong_origin(self) -> None:
        with tempfile.TemporaryDirectory() as temp_dir:
            cache_root = Path(temp_dir)
            source_path = cache_root / "three"
            source_path.mkdir()
            subprocess.run(["git", "init", "-q", str(source_path)], check=True)
            subprocess.run(["git", "-C", str(source_path), "config", "user.email", "test@example.com"], check=True)
            subprocess.run(["git", "-C", str(source_path), "config", "user.name", "Test"], check=True)
            (source_path / "LICENSE").write_text("MIT test license\n")
            subprocess.run(["git", "-C", str(source_path), "add", "LICENSE"], check=True)
            subprocess.run(["git", "-C", str(source_path), "commit", "-qm", "fixture"], check=True)
            commit = subprocess.check_output(
                ["git", "-C", str(source_path), "rev-parse", "HEAD"], text=True
            ).strip()
            subprocess.run(
                ["git", "-C", str(source_path), "remote", "add", "origin", "https://example.invalid/three.git"],
                check=True,
            )
            source = {
                "id": "three",
                "repository": "https://github.com/mrdoob/three.js.git",
                "commit": commit,
                "license_path": "LICENSE",
                "license_sha256": hashlib.sha256(b"MIT test license\n").hexdigest(),
            }

            with self.assertRaisesRegex(VendorVerificationError, "origin"):
                verify_source(source, cache_root)


if __name__ == "__main__":
    unittest.main()
