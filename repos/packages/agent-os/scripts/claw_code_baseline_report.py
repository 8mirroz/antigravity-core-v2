#!/usr/bin/env python3
from __future__ import annotations

import argparse
import json
from collections import Counter
from pathlib import Path
from typing import Any


def _load_json(path: Path, fallback: Any) -> Any:
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except Exception:
        return fallback


def _load_jsonl(path: Path) -> list[dict[str, Any]]:
    if not path.exists():
        return []
    rows: list[dict[str, Any]] = []
    for raw in path.read_text(encoding="utf-8").splitlines():
        if not raw.strip():
            continue
        try:
            payload = json.loads(raw)
        except Exception:
            continue
        if isinstance(payload, dict):
            rows.append(payload)
    return rows


def _provider(row: dict[str, Any]) -> str:
    return str(row.get("runtime_provider") or row.get("data", {}).get("runtime_provider") or "")


def build_baseline_report(trace_rows: list[dict[str, Any]], matrix: dict[str, Any]) -> dict[str, Any]:
    claw_rows = [row for row in trace_rows if _provider(row) == "claw_code"]
    selected = [row for row in claw_rows if row.get("event_type") == "runtime_provider_selected"]
    fallback = [row for row in claw_rows if row.get("event_type") == "runtime_provider_fallback"]
    recovery = [row for row in claw_rows if row.get("event_type") == "runtime_recovery_attempted"]
    degraded = [row for row in claw_rows if row.get("event_type") == "runtime_degraded_mode_entered"]
    completed = [row for row in claw_rows if row.get("event_type") == "agent_run_completed"]

    durations = [int(row.get("duration_ms") or 0) for row in completed if int(row.get("duration_ms") or 0) > 0]
    recovery_types = Counter(str(row.get("data", {}).get("failure_type") or "unknown") for row in recovery)
    profile_counts = Counter(str(row.get("runtime_profile") or "default") for row in selected)

    recommendations: list[dict[str, Any]] = []
    for name, row in (matrix.get("profiles") or {}).items():
        if not isinstance(row, dict):
            continue
        if row.get("runtime_provider") != "claw_code":
            continue
        recommendations.append(
            {
                "profile_id": str(name),
                "runtime_profile": str(row.get("runtime_profile") or ""),
                "task_types": list(row.get("task_types") or []),
                "max_chain_length": row.get("max_chain_length"),
                "max_cost_usd_per_run": row.get("max_cost_usd_per_run"),
            }
        )

    selected_runs = len(selected)
    fallback_runs = len(fallback)
    return {
        "summary": {
            "claw_code_selected_runs": selected_runs,
            "claw_code_fallback_runs": fallback_runs,
            "fallback_rate": round((fallback_runs / selected_runs), 4) if selected_runs else 0.0,
            "recovery_attempts": len(recovery),
            "degraded_mode_entries": len(degraded),
            "avg_duration_ms": round(sum(durations) / len(durations), 2) if durations else 0.0,
        },
        "recovery_by_failure_type": dict(recovery_types),
        "runtime_profile_usage": dict(profile_counts),
        "recommended_profiles": recommendations,
    }


def main() -> int:
    parser = argparse.ArgumentParser(description="Generate claw_code baseline report from trace events.")
    parser.add_argument("--trace-file", default="logs/agent_traces.jsonl", help="Path to trace JSONL")
    parser.add_argument("--matrix", default="configs/tooling/runtime_benchmark_matrix.json", help="Path to runtime benchmark matrix JSON")
    parser.add_argument("--out", default="docs/ki/claw_code_baseline_report.json", help="Output JSON report path")
    args = parser.parse_args()

    trace_file = Path(args.trace_file).resolve()
    matrix_path = Path(args.matrix).resolve()
    out_path = Path(args.out).resolve()

    report = build_baseline_report(
        trace_rows=_load_jsonl(trace_file),
        matrix=_load_json(matrix_path, fallback={"profiles": {}}),
    )

    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(report, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
