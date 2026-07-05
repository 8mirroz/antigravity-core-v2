"""
Hashing utilities for GASS (deduplication + integrity).

Strictly adapted from proven patterns in agent-os/src/agent_os/active_set_lib.py
(sha256_file, sha256_tree) + memory dedup logic.
Deterministic, safe for manifests.
"""
from __future__ import annotations

import hashlib
import json
from pathlib import Path
from typing import Iterable


def sha256_bytes(data: bytes) -> str:
    """Simple stable hash for small payloads."""
    return hashlib.sha256(data).hexdigest()


def sha256_file(path: Path) -> str:
    """Streaming SHA-256 of a regular file (1 MiB chunks)."""
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()


def sha256_tree(root: Path) -> str:
    """
    Deterministic tree hash for a directory (for organized asset integrity).

    Includes relative path + content hash for all regular files.
    Excludes: __pycache__/, *.pyc, .gass internal (if desired by caller).
    Mirrors active_set_lib exactly for compatibility/auditability.
    """
    root = root.resolve()
    entries: list[tuple[str, str]] = []
    for p in sorted(root.rglob("*")):
        if p.is_dir():
            continue
        rel = p.relative_to(root).as_posix()
        if rel.startswith("__pycache__/") or rel.endswith(".pyc"):
            continue
        if ".gass" in rel.split("/"):  # sidecars are metadata, not content
            continue
        entries.append((rel, sha256_file(p)))

    payload = json.dumps(entries, separators=(",", ":"), ensure_ascii=False).encode("utf-8")
    return sha256_bytes(payload)


def sha256_zip_contents(zip_bytes: bytes) -> str:
    """Hash of the raw zip bytes (used for dedup before extraction)."""
    return sha256_bytes(zip_bytes)


def compute_content_fingerprint(files: Iterable[tuple[str, bytes]]) -> str:
    """Optional helper: fingerprint of (name, content) pairs for advanced dedup."""
    items = sorted((name, sha256_bytes(content)) for name, content in files)
    return sha256_bytes(json.dumps(items, separators=(",", ":")).encode("utf-8"))
