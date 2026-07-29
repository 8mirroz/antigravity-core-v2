#!/usr/bin/env python3
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "repos/packages/agent-os/src"))
from agent_os.ui_supply_chain import validate_ui_supply_chain

def main() -> int:
    parser = argparse.ArgumentParser(description="Fail-closed UI supply-chain validation")
    parser.add_argument("--offline", action="store_true")
    parser.add_argument("--network-drift-scan", action="store_true")
    parser.add_argument("--json", action="store_true")
    args = parser.parse_args()
    if args.network_drift_scan:
        report = {"valid": False, "mode": "diagnostic_only", "errors": ["network drift scan requires an approved runtime executor"]}
    else:
        report = validate_ui_supply_chain(ROOT)
        report["mode"] = "offline"
    print(json.dumps(report, ensure_ascii=False, indent=2) if args.json else report)
    return 0 if report["valid"] else 1
if __name__ == "__main__":
    raise SystemExit(main())
