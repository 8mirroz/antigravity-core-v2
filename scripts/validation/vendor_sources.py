#!/usr/bin/env python3
"""Bootstrap and verify reproducible local vendor source checkouts."""

from __future__ import annotations

import argparse
import hashlib
import json
import re
import subprocess
import sys
from pathlib import Path
from typing import Any


WORKSPACE_ROOT = Path(__file__).resolve().parents[2]
DEFAULT_LOCK_PATH = WORKSPACE_ROOT / "configs/governance/vendor-sources.lock.json"
DEFAULT_CACHE_ROOT = WORKSPACE_ROOT / "sandbox/runtime/vendor-sources/threejs-ecosystem"
REQUIRED_SOURCE_IDS = {"three", "react-three-fiber", "drei", "postprocessing"}
COMMIT_PATTERN = re.compile(r"^[0-9a-f]{40}$")


class VendorVerificationError(RuntimeError):
    """Raised when a source lock or local checkout cannot be trusted."""


def _run_git(*args: str, cwd: Path | None = None) -> str:
    result = subprocess.run(
        ["git", *args],
        cwd=cwd,
        check=False,
        text=True,
        capture_output=True,
    )
    if result.returncode:
        detail = result.stderr.strip() or result.stdout.strip()
        raise VendorVerificationError(f"git {' '.join(args)} failed: {detail}")
    return result.stdout.strip()


def _sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def load_lock(lock_path: Path) -> dict[str, Any]:
    try:
        lock = json.loads(lock_path.read_text(encoding="utf-8"))
    except FileNotFoundError as error:
        raise VendorVerificationError(f"vendor lock is missing: {lock_path}") from error
    except json.JSONDecodeError as error:
        raise VendorVerificationError(f"vendor lock is invalid JSON: {error}") from error

    if lock.get("schema_version") != "vendor-sources/v1":
        raise VendorVerificationError("vendor lock must use schema_version vendor-sources/v1")

    sources = lock.get("sources")
    if not isinstance(sources, list):
        raise VendorVerificationError("vendor lock sources must be a list")

    ids = {source.get("id") for source in sources if isinstance(source, dict)}
    missing = sorted(REQUIRED_SOURCE_IDS - ids)
    if missing:
        raise VendorVerificationError(f"vendor lock missing required sources: {', '.join(missing)}")
    if len(ids) != len(sources):
        raise VendorVerificationError("vendor lock source ids must be unique")

    for source in sources:
        if not isinstance(source, dict):
            raise VendorVerificationError("vendor lock source entries must be objects")
        required = {"id", "repository", "ref", "commit", "license_path", "license_sha256"}
        missing_fields = sorted(required - source.keys())
        if missing_fields:
            raise VendorVerificationError(
                f"vendor source {source.get('id', '<unknown>')} missing fields: {', '.join(missing_fields)}"
            )
        if not COMMIT_PATTERN.fullmatch(source["commit"]):
            raise VendorVerificationError(f"vendor source {source['id']} has an invalid commit")
        if not re.fullmatch(r"[0-9a-f]{64}", source["license_sha256"]):
            raise VendorVerificationError(f"vendor source {source['id']} has an invalid license SHA-256")
        if not source["repository"].startswith("https://github.com/"):
            raise VendorVerificationError(f"vendor source {source['id']} must use an official HTTPS GitHub repository")

    return lock


def verify_source(source: dict[str, str], cache_root: Path) -> None:
    source_path = cache_root / source["id"]
    if not source_path.is_dir():
        raise VendorVerificationError(f"vendor source {source['id']} is missing: {source_path}")

    git_root = Path(_run_git("rev-parse", "--show-toplevel", cwd=source_path)).resolve()
    if git_root != source_path.resolve():
        raise VendorVerificationError(f"vendor source {source['id']} is not an isolated git checkout")
    origin = _run_git("remote", "get-url", "origin", cwd=source_path)
    if origin != source["repository"]:
        raise VendorVerificationError(f"vendor source {source['id']} origin does not match lock")
    if _run_git("rev-parse", "HEAD", cwd=source_path) != source["commit"]:
        raise VendorVerificationError(f"vendor source {source['id']} is not at locked commit {source['commit']}")
    if _run_git("status", "--porcelain", cwd=source_path):
        raise VendorVerificationError(f"vendor source {source['id']} working tree is not clean")

    license_path = source_path / source["license_path"]
    if not license_path.is_file():
        raise VendorVerificationError(f"vendor source {source['id']} license is missing: {license_path}")
    if _sha256(license_path) != source["license_sha256"]:
        raise VendorVerificationError(f"vendor source {source['id']} license SHA-256 does not match lock")


def bootstrap_source(source: dict[str, str], cache_root: Path) -> None:
    source_path = cache_root / source["id"]
    if source_path.exists():
        verify_source(source, cache_root)
        return

    cache_root.mkdir(parents=True, exist_ok=True)
    _run_git("clone", "--filter=blob:none", "--no-checkout", source["repository"], str(source_path))
    _run_git("fetch", "--depth=1", "origin", source["commit"], cwd=source_path)
    _run_git("checkout", "--detach", source["commit"], cwd=source_path)
    verify_source(source, cache_root)


def run(action: str, lock_path: Path, cache_root: Path) -> None:
    lock = load_lock(lock_path)
    sources = {source["id"]: source for source in lock["sources"]}
    for source_id in sorted(REQUIRED_SOURCE_IDS):
        source = sources[source_id]
        if action == "bootstrap":
            bootstrap_source(source, cache_root)
        verify_source(source, cache_root)
        print(f"verified {source_id} at {source['commit']}")


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=("bootstrap", "verify"))
    parser.add_argument("--lock", type=Path, default=DEFAULT_LOCK_PATH)
    parser.add_argument("--cache-root", type=Path, default=DEFAULT_CACHE_ROOT)
    return parser.parse_args()


def main() -> int:
    args = parse_args()
    try:
        run(args.action, args.lock, args.cache_root)
    except VendorVerificationError as error:
        print(f"vendor verification failed: {error}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
