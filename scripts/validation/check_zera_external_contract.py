#!/usr/bin/env python3
from __future__ import annotations

import json
import os
import sys
from pathlib import Path


def main() -> int:
    repo_root = Path(__file__).resolve().parents[2]
    zera_root = Path(os.getenv("ZERA_REPO_ROOT", "/Users/user/zera")).expanduser().resolve()

    required_external = [
        zera_root / "scripts" / "zera" / "zera-command.sh",
        zera_root / "scripts" / "zera" / "zera_command_runtime.py",
        zera_root / "configs" / "tooling" / "zera_command_registry.yaml",
        zera_root / "configs" / "tooling" / "zera_client_profiles.yaml",
        zera_root / "repos" / "packages" / "agent-os" / "src" / "agent_os" / "zera_command_os.py",
    ]
    required_local_shims = [
        repo_root / "scripts" / "zera_command_runtime.py",
        repo_root / "scripts" / "zera" / "zera-command.sh",
        repo_root / "scripts" / "zera" / "zera-evolutionctl",
    ]

    missing_external = [str(path) for path in required_external if not path.exists()]
    missing_local = [str(path) for path in required_local_shims if not path.exists()]

    payload = {
        "status": "ok" if not missing_external and not missing_local else "error",
        "zera_repo_root": str(zera_root),
        "missing_external": missing_external,
        "missing_local_shims": missing_local,
    }

    as_json = "--json" in sys.argv[1:]
    if as_json:
        print(json.dumps(payload, ensure_ascii=False, indent=2))
    else:
        print(payload)

    return 0 if payload["status"] == "ok" else 1


if __name__ == "__main__":
    raise SystemExit(main())
