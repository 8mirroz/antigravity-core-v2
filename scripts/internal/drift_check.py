#!/usr/bin/env python3
"""Drift detection CLI — called by `make drift`."""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SRC = ROOT / "repos/packages/agent-os/src"
sys.path.insert(0, str(SRC))

from agent_os.auto_update_engine import AutoUpdateEngine

engine = AutoUpdateEngine(ROOT)
traces = engine._load_traces()
metrics = engine._ks_monitor._compute_metrics(traces)

if not metrics:
    print("No traces found — drift check skipped.")
    sys.exit(0)

signals = engine._run_drift_detection(metrics)
any_fired = False
for s in signals:
    status = "🔴 FIRED" if s.fired else "✅ ok"
    print(f"{status}  {s.name}: {s.value:.3f} (threshold {s.threshold})")
    if s.fired:
        any_fired = True
        for r in s.response:
            print(f"       → {r}")

print()
print("Metrics:", {k: round(v, 3) for k, v in metrics.items() if k != "total_traces"})
sys.exit(1 if any_fired else 0)
