#!/usr/bin/env python3
"""Compatibility wrapper for catalog rebuild entrypoint.

Canonical implementation lives in scripts/internal/re_catalog.py.
"""

from __future__ import annotations

import os
import sys
from pathlib import Path


def main() -> int:
    target = Path(__file__).resolve().parent / "internal" / "re_catalog.py"
    if not target.exists():
        print(f"ERROR: missing catalog script: {target}", file=sys.stderr)
        return 2
    os.execv(sys.executable, [sys.executable, str(target), *sys.argv[1:]])
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
