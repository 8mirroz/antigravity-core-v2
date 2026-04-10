#!/usr/bin/env python3
"""Kill-switch check CLI — called by `make kill-switch-check`."""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SRC = ROOT / "repos/packages/agent-os/src"
sys.path.insert(0, str(SRC))

from agent_os.kill_switch_monitor import KillSwitchMonitor

mon = KillSwitchMonitor(ROOT)
s = mon.summary()

print(f"Fired: {s['fired_count']}/{s['total_switches']}")
for name in s["fired_names"]:
    print(f"  🔴 {name}")
if not s["fired_names"]:
    print("  ✅ all clear")

metrics = {k: round(v, 3) for k, v in s["metrics"].items() if k != "total_traces"}
print("Metrics:", metrics)
sys.exit(1 if s["fired_count"] > 0 else 0)
