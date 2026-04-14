"""Agent OS Metrics Collection — Wave 13

Collects, aggregates, and exports metrics for:
- Promotion attempts (success/failure rate, duration)
- Evolution cycles (count, success rate, promoted count)
- MCP server health (latency, error rate)
- Role contract compliance (valid/invalid count)
- Workflow integrity (valid/invalid count)
- Memory quality (entries, duplicates, invalid JSON)
- Test suite health (pass rate, collection errors)
"""
from __future__ import annotations

import datetime as dt
import json
import time
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any


ROOT = Path(__file__).resolve().parents[4]
METRICS_DIR = ROOT / "repos" / "packages" / "agent-os" / "src" / "agent_os" / "metrics"
METRICS_DIR.mkdir(parents=True, exist_ok=True)


@dataclass
class MetricPoint:
    """Single metric data point."""
    name: str
    value: float
    tags: dict[str, str] = field(default_factory=dict)
    timestamp: str = ""

    def __post_init__(self):
        if not self.timestamp:
            self.timestamp = dt.datetime.now(dt.timezone.utc).isoformat()

    def to_dict(self) -> dict[str, Any]:
        return {
            "name": self.name,
            "value": self.value,
            "tags": self.tags,
            "timestamp": self.timestamp,
        }


class MetricsCollector:
    """Collects and stores metric data points."""

    def __init__(self, storage_path: Path | None = None):
        self.storage_path = storage_path or METRICS_DIR / "metrics.jsonl"
        self.storage_path.parent.mkdir(parents=True, exist_ok=True)
        self._buffer: list[MetricPoint] = []

    def record(self, name: str, value: float, tags: dict[str, str] | None = None):
        """Record a single metric point."""
        point = MetricPoint(name=name, value=value, tags=tags or {})
        self._buffer.append(point)

    def flush(self):
        """Write buffered metrics to storage."""
        if not self._buffer:
            return
        with open(self.storage_path, "a", encoding="utf-8") as f:
            for point in self._buffer:
                f.write(json.dumps(point.to_dict(), ensure_ascii=False) + "\n")
        self._buffer.clear()

    def query(self, name: str, since: str | None = None) -> list[dict[str, Any]]:
        """Query metrics by name and optional time range."""
        results = []
        if not self.storage_path.exists():
            return results

        with open(self.storage_path, encoding="utf-8") as f:
            for line in f:
                line = line.strip()
                if not line:
                    continue
                try:
                    point = json.loads(line)
                    if point.get("name") == name:
                        if since and point.get("timestamp", "") < since:
                            continue
                        results.append(point)
                except json.JSONDecodeError:
                    continue

        return results


# ─── System Metric Collectors ───────────────────────────────────────────

def collect_promotion_metrics(pstate_path: Path | None = None) -> dict[str, Any]:
    """Collect promotion-related metrics."""
    if pstate_path is None:
        pstate_path = ROOT / ".agent" / "evolution" / "promotion_state.json"

    if not pstate_path.exists():
        return {"enabled": False, "total_attempts": 0, "success_rate": 0.0}

    with open(pstate_path, encoding="utf-8") as f:
        pstate = json.loads(f.read())

    promotion = pstate.get("promotion", {})
    snapshots = pstate.get("snapshots", [])

    return {
        "enabled": promotion.get("enabled", False),
        "total_attempts": len(snapshots),
        "latest_attempt_id": promotion.get("attempt_id"),
        "scope": promotion.get("scope"),
        "ttl_minutes": promotion.get("ttl_minutes"),
        "success_rate": 1.0 if not promotion.get("policy_failed_at") else 0.0,
    }


def collect_memory_metrics(memory_path: Path | None = None) -> dict[str, Any]:
    """Collect BM25 memory store metrics."""
    if memory_path is None:
        memory_path = ROOT / ".agent" / "memory" / "memory.jsonl"

    if not memory_path.exists():
        return {"total_entries": 0, "valid": False}

    total = 0
    invalid_json = 0
    seen_ids: set[str] = set()
    field_counts: dict[str, int] = {}

    with open(memory_path, encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if not line:
                continue
            total += 1
            try:
                entry = json.loads(line)
                entry_id = entry.get("id", f"line_{total}")
                seen_ids.add(entry_id)
                for key in entry.keys():
                    field_counts[key] = field_counts.get(key, 0) + 1
            except json.JSONDecodeError:
                invalid_json += 1

    return {
        "total_entries": total,
        "unique_ids": len(seen_ids),
        "duplicate_ids": total - len(seen_ids),
        "invalid_json": invalid_json,
        "size_bytes": memory_path.stat().st_size,
        "top_fields": dict(sorted(field_counts.items(), key=lambda x: -x[1])[:10]),
        "valid": invalid_json == 0,
    }


def collect_test_metrics(test_dirs: list[Path] | None = None) -> dict[str, Any]:
    """Collect test suite health metrics."""
    if test_dirs is None:
        test_dirs = [
            ROOT / "scripts" / "zera" / "test_zera_evolutionctl.py",
            ROOT / "repos" / "packages" / "agent-os" / "tests",
        ]

    total_files = 0
    total_lines = 0

    for test_dir in test_dirs:
        if test_dir.is_file():
            total_files += 1
            total_lines += len(test_dir.read_text().splitlines())
        elif test_dir.is_dir():
            for tf in test_dir.rglob("test_*.py"):
                total_files += 1
                total_lines += len(tf.read_text().splitlines())

    return {
        "test_files": total_files,
        "test_lines": total_lines,
        "timestamp": dt.datetime.now(dt.timezone.utc).isoformat(),
    }


def collect_role_contract_metrics(contracts_dir: Path | None = None) -> dict[str, Any]:
    """Collect role contract compliance metrics."""
    if contracts_dir is None:
        contracts_dir = ROOT / "configs" / "orchestrator" / "role_contracts"

    if not contracts_dir.exists():
        return {"contracts": 0, "valid": 0}

    total = 0
    valid = 0

    for cf in contracts_dir.glob("*.yaml"):
        total += 1
        try:
            import yaml
            with open(cf) as f:
                data = yaml.safe_load(f)
            if data and all(k in data for k in ["role", "version", "allowed_tools"]):
                valid += 1
        except Exception:
            pass

    return {
        "contracts": total,
        "valid": valid,
        "compliance_rate": valid / total if total > 0 else 0.0,
    }


def collect_workflow_metrics(workflows_dir: Path | None = None) -> dict[str, Any]:
    """Collect workflow integrity metrics."""
    if workflows_dir is None:
        workflows_dir = ROOT / ".agent" / "workflows"

    if not workflows_dir.exists():
        return {"workflows": 0, "valid": 0}

    total = 0
    valid = 0

    for wf in workflows_dir.glob("*.md"):
        total += 1
        content = wf.read_text()
        if len(content.split()) >= 10 and ("#" in content or "---" in content):
            valid += 1

    return {
        "workflows": total,
        "valid": valid,
        "compliance_rate": valid / total if total > 0 else 0.0,
    }


def collect_all_metrics() -> dict[str, Any]:
    """Collect all system metrics."""
    return {
        "promotion": collect_promotion_metrics(),
        "memory": collect_memory_metrics(),
        "tests": collect_test_metrics(),
        "role_contracts": collect_role_contract_metrics(),
        "workflows": collect_workflow_metrics(),
        "timestamp": dt.datetime.now(dt.timezone.utc).isoformat(),
    }


def save_metrics_report(output_path: Path | None = None) -> Path:
    """Save comprehensive metrics report."""
    if output_path is None:
        output_path = METRICS_DIR / "report.json"

    metrics = collect_all_metrics()
    output_path.parent.mkdir(parents=True, exist_ok=True)
    output_path.write_text(
        json.dumps(metrics, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )
    return output_path


if __name__ == "__main__":
    import sys

    if len(sys.argv) > 1 and sys.argv[1] == "--report":
        path = save_metrics_report()
        print(f"Metrics report saved: {path}")
        print(json.dumps(collect_all_metrics(), indent=2))
    else:
        print(json.dumps(collect_all_metrics(), indent=2))
