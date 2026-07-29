#!/usr/bin/env python3
from __future__ import annotations

from pathlib import Path


def detect_repo_root(start: Path | None = None) -> Path:
    current = (start or Path(__file__)).resolve()
    anchors = [current]
    anchors.extend(current.parents)

    for anchor in anchors:
        candidate = anchor if anchor.is_dir() else anchor.parent
        if (
            (candidate / "configs").exists()
            and (candidate / "repos").exists()
            and (candidate / "genesis").exists()
        ):
            return candidate

    raise RuntimeError(f"Unable to resolve repository root from {current}")


def resolve_from_repo_root(repo_root: Path, raw_path: str) -> Path:
    path = Path(raw_path)
    if path.is_absolute():
        return path
    return repo_root / path
