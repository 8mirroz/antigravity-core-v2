#!/usr/bin/env python3
"""AutoUpdateEngine CLI — called by `make update`."""
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SRC = ROOT / "repos/packages/agent-os/src"
sys.path.insert(0, str(SRC))

from agent_os.auto_update_engine import AutoUpdateEngine

engine = AutoUpdateEngine(ROOT)
report = engine.run()
d = report.to_dict()

print(json.dumps(d, indent=2, ensure_ascii=False))
print()

fired_ks = d.get("kill_switches_fired", [])
print(f"Kill switches fired : {fired_ks if fired_ks else 'none'}")

drift = d.get("drift_signals_fired", [])
print(f"Drift signals       : {drift if drift else 'clean'}")

actions = d.get("actions_taken", [])
print(f"Actions taken       : {actions if actions else 'none'}")

print(f"Blocked             : {d.get('blocked_by_kill_switch', False)}")
