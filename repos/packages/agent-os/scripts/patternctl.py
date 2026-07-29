#!/usr/bin/env python3
"""Executable script wrapper for patternctl CLI tool."""

import sys
from pathlib import Path

# Add src directory to python sys.path if not present
src_dir = Path(__file__).resolve().parent.parent / "src"
if str(src_dir) not in sys.path:
    sys.path.insert(0, str(src_dir))

from agent_os.pattern_intelligence.cli import main

if __name__ == "__main__":
    sys.exit(main())
