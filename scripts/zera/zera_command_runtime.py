#!/usr/bin/env python3
from __future__ import annotations

import os
import subprocess
import sys
from pathlib import Path


def main() -> int:
    target_root = Path(os.getenv("ZERA_REPO_ROOT", "/Users/user/zera")).expanduser().resolve()
    target = target_root / "scripts" / "zera" / "zera_command_runtime.py"
    if not target.exists():
        print(f"Zera runtime script not found: {target}", file=sys.stderr)
        return 2
    proc = subprocess.run([sys.executable, str(target), *sys.argv[1:]], check=False)
    return int(proc.returncode)


if __name__ == "__main__":
    raise SystemExit(main())
