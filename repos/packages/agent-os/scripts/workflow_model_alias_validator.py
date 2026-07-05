#!/usr/bin/env python3

from __future__ import annotations

import sys
from pathlib import Path

SCRIPT_DIR = Path(__file__).resolve().parent
SRC_DIR = SCRIPT_DIR.parent / "src"
if str(SRC_DIR) not in sys.path:
    sys.path.insert(0, str(SRC_DIR))

from agent_os import workflow_model_alias_validator as _impl

repo_root = _impl.repo_root
build_report = _impl.build_report
_scan_file = _impl._scan_file
main = _impl.main


if __name__ == "__main__":
    raise SystemExit(main())
