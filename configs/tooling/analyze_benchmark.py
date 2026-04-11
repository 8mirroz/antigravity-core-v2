from __future__ import annotations

import argparse
import json
import logging
import os
from collections import Counter, defaultdict
from dataclasses import asdict, dataclass, field
from datetime import datetime, timezone
from pathlib import Path
from statistics import mean
from typing import Any, Sequence


LOG = logging.getLogger("benchmark_pipeline")
SUCCESS_STATUSES = {"ok", "pass", "success", "completed"}
BENCHMARK_EVENT_TYPES = {"benchmark_run_completed", "eval_run_completed"}


@dataclass
class Config:
    trace_file: Path
    docs_dir: Path
    reports_subdir: str
    history_file: str
    latest_md_file: str
    latest_json_file: str
    anomalies_file: str
    expected_cases_default: int
    latency_bad_threshold_sec: float
    latency_warn_threshold_sec: float
    token_ideal_total: int
    token_bad_total: int
    weights: dict[str, float]
    gate_file: str
    gate_thresholds: dict[str, float]


@dataclass
class BenchmarkCaseResult:
    case_id: str
    status: str
    duration: float = 0.0
    attempts: int = 1
    escalated: bool = False
    escalation_reason: str | None = None
    input_tokens: int = 0
    output_tokens: int = 0
    total_tokens: int = 0
    model: str | None = None
    timestamp: str | None = None
    error: str | None = None
    failure_mode: str | None = None
    case_run_id: str | None = None
    orchestration_path: str | None = None
    source_policy_blocked: bool = False


@dataclass
class BenchmarkRun:
    run_id: str
    created_at: str
    suite_name: str | None
    cases: list[BenchmarkCaseResult]
    trace_lines_read: int
    malformed_lines: int
    orphan_summary_events: int = 0
    benchmark_case_counts: dict[str, int] = field(default_factory=dict)
    linked_summary_counts: dict[str, int] = field(default_factory=dict)

    @property
    def total_cases(self) -> int:
        return len(self.cases)


def repo_root_from_script() -> Path:
    return Path(__file__).resolve().parents[2]


def default_config(repo_root: Path) -> Config:
    return Config(
        trace_file=repo_root / "logs" / "agent_traces.jsonl",
        docs_dir=repo_root / "docs" / "ki",
        reports_subdir="benchmark_reports",
        history_file="benchmark_history.json",
        latest_md_file="benchmark_latest.md",
        latest_json_file="benchmark_latest.json",
        anomalies_file="benchmark_anomalies.json",
        expected_cases_default=4,
        latency_bad_threshold_sec=30.0,
        latency_warn_threshold_sec=20.0,
        token_ideal_total=5000,
        token_bad_total=25000,
        weights={
            "pass_rate": 0.30,
            "first_pass_success": 0.20,
            "non_escalation": 0.20,
            "latency_efficiency": 0.15,
            "token_efficiency": 0.15,
        },
        gate_file="benchmark_gate.json",
        gate_thresholds={
            "score_min": 0.70,
            "pass_rate_min": 0.80,
            "p95_duration_max": 40.0,
            "report_confidence_min": 0.75,
        },
    )


def parse_args(argv: Sequence[str] | None = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Generate benchmark reports from agent traces.")
    parser.add_argument("--config", help="Path to benchmark_config.json")
    parser.add_argument("--suite-manifest", help="Path to suite_manifest.json or benchmark_suite.json")
    parser.add_argument("--run-id", help="Explicit benchmark run_id to reconstruct")
    parser.add_argument("--repo-root", help="Override repo root for resolving relative config paths")
    parser.add_argument("--strict", action="store_true", help="Return non-zero exit code if gate checks fail")
    parser.add_argument("--min-score", type=float, help="Override gate threshold for minimum score")
    parser.add_argument("--min-pass-rate", type=float, help="Override gate threshold for minimum pass rate")
    parser.add_argument("--max-p95", type=float, help="Override gate threshold for maximum p95 duration (seconds)")
    parser.add_argument("--min-report-confidence", type=float, help="Override gate threshold for minimum report confidence")
    parser.add_argument("--json-only", action="store_true", help="Write JSON outputs only")
    parser.add_argument("--verbose", action="store_true", help="Enable debug logging")
    return parser.parse_args(argv)


def setup_logging(verbose: bool) -> None:
    logging.basicConfig(
        level=logging.DEBUG if verbose else logging.INFO,
        format="%(asctime)s %(levelname)s %(name)s: %(message)s",
    )


def load_json(path: Path, default: Any) -> Any:
    if not path.exists():
        return default
    try:
        with path.open("r", encoding="utf-8") as handle:
            return json.load(handle)
    except Exception as exc:
        LOG.warning("Failed to load JSON from %s: %s", path, exc)
        return default


def resolve_path(raw_path: str | None, *, repo_root: Path, fallback: Path) -> Path:
    """Resolve a config-supplied path, constraining it to repo_root (CWE-22)."""
    if not raw_path:
        return fallback
    path = Path(raw_path)
    resolved = (path if path.is_absolute() else repo_root / path).resolve()
    try:
        resolved.relative_to(repo_root.resolve())
    except ValueError:
        raise ValueError(
            f"Path traversal rejected: '{raw_path}' resolves outside repo_root '{repo_root}'"
        )
    return resolved


def load_config(path: Path | None, *, repo_root: Path) -> Config:
    defaults = default_config(repo_root)
    if path is None:
        default_path = repo_root / "configs" / "tooling" / "benchmark_config.json"
        path = default_path if default_path.exists() else None
    raw = load_json(path, {}) if path else {}

    weights = dict(defaults.weights)
    if isinstance(raw.get("weights"), dict):
        for key, value in raw["weights"].items():
            try:
                weights[str(key)] = float(value)
            except Exception:
                continue

    gate_thresholds = dict(defaults.gate_thresholds)
    if isinstance(raw.get("gate_thresholds"), dict):
        for key, value in raw["gate_thresholds"].items():
            try:
                gate_thresholds[str(key)] = float(value)
            except Exception:
                continue

    return Config(
        trace_file=resolve_path(raw.get("trace_file"), repo_root=repo_root, fallback=defaults.trace_file),
        docs_dir=resolve_path(raw.get("docs_dir"), repo_root=repo_root, fallback=defaults.docs_dir),
        reports_subdir=str(raw.get("reports_subdir") or defaults.reports_subdir),
        history_file=str(raw.get("history_file") or defaults.history_file),
        latest_md_file=str(raw.get("latest_md_file") or defaults.latest_md_file),
        latest_json_file=str(raw.get("latest_json_file") or defaults.latest_json_file),
        anomalies_file=str(raw.get("anomalies_file") or defaults.anomalies_file),
        expected_cases_default=int(raw.get("expected_cases_default") or defaults.expected_cases_default),
        latency_bad_threshold_sec=float(raw.get("latency_bad_threshold_sec") or defaults.latency_bad_threshold_sec),
        latency_warn_threshold_sec=float(raw.get("latency_warn_threshold_sec") or defaults.latency_warn_threshold_sec),
        token_ideal_total=int(raw.get("token_ideal_total") or defaults.token_ideal_total),
        token_bad_total=int(raw.get("token_bad_total") or defaults.token_bad_total),
        weights=weights,
        gate_file=str(raw.get("gate_file") or defaults.gate_file),
        gate_thresholds=gate_thresholds,
    )


def load_suite_manifest(path: Path | None) -> dict[str, Any] | None:
    if path is None or not path.exists():
        return None

    manifest = load_json(path, None)
    if not isinstance(manifest, dict):
        return None

    if isinstance(manifest.get("expected_case_ids"), list):
        expected_case_ids = [str(case_id) for case_id in manifest["expected_case_ids"] if str(case_id).strip()]
        return {
            "suite_name": str(manifest.get("suite_name") or path.stem),
            "expected_case_ids": expected_case_ids,
        }

    test_cases = manifest.get("test_cases")
    if isinstance(test_cases, list):
        expected_case_ids = [
            str(case.get("id"))
            for case in test_cases
            if isinstance(case, dict) and str(case.get("id") or "").strip()
        ]
        return {
            "suite_name": str(manifest.get("suite_name") or path.stem),
            "expected_case_ids": expected_case_ids,
        }

    return None


def safe_jsonl_read(path: Path) -> tuple[list[dict[str, Any]], int, int]:
    events: list[dict[str, Any]] = []
    total_lines = 0
    malformed = 0

    if not path.exists():
        return events, total_lines, malformed

    with path.open("r", encoding="utf-8") as handle:
        for raw_line in handle:
            total_lines += 1
            line = raw_line.strip()
            if not line:
                continue
            try:
                row = json.loads(line)
            except json.JSONDecodeError:
                malformed += 1
                continue
            if isinstance(row, dict):
                events.append(row)
            else:
                malformed += 1

    return events, total_lines, malformed


def parse_ts(event: dict[str, Any]) -> str:
    return str(
        event.get("timestamp")
        or event.get("ts")
        or event.get("created_at")
        or datetime.now(tz=timezone.utc).isoformat()
    )


def event_run_id(event: dict[str, Any]) -> str | None:
    data = event.get("data") if isinstance(event.get("data"), dict) else {}
    run_id = (
        event.get("run_id")
        or data.get("run_id")
        or data.get("benchmark_run_id")
        or data.get("suite_run_id")
    )
    return str(run_id) if run_id else None


def event_suite_name(event: dict[str, Any]) -> str | None:
    data = event.get("data") if isinstance(event.get("data"), dict) else {}
    suite_name = data.get("suite_name") or event.get("suite_name")
    return str(suite_name) if suite_name else None


def normalize_status(status: str | None) -> str:
    normalized = str(status or "unknown").strip().lower()
    if normalized in SUCCESS_STATUSES:
        return "ok"
    if normalized in {"error", "fail", "failure"}:
        return "error"
    return normalized or "unknown"


def group_events_by_run(events: list[dict[str, Any]]) -> dict[str, list[dict[str, Any]]]:
    grouped: dict[str, list[dict[str, Any]]] = defaultdict(list)
    fallback_counter = 0

    for event in events:
        run_id = event_run_id(event)
        if not run_id and str(event.get("event_type") or "") in BENCHMARK_EVENT_TYPES.union({"task_run_summary"}):
            fallback_counter += 1
            run_id = f"orphan_run_{fallback_counter}"
        if run_id:
            grouped[run_id].append(event)

    return grouped


def select_run(grouped: dict[str, list[dict[str, Any]]], explicit_run_id: str | None) -> tuple[str, list[dict[str, Any]]]:
    if explicit_run_id:
        if explicit_run_id not in grouped:
            raise ValueError(f"Requested run_id not found: {explicit_run_id}")
        return explicit_run_id, grouped[explicit_run_id]

    candidates: list[tuple[str, str, list[dict[str, Any]]]] = []
    for run_id, events in grouped.items():
        if any(str(event.get("event_type") or "") == "benchmark_run_completed" for event in events):
            latest_ts = max(parse_ts(event) for event in events)
            candidates.append((run_id, latest_ts, events))

    if not candidates:
        raise ValueError("No benchmark_run_completed events found.")

    candidates.sort(key=lambda item: item[1])
    run_id, _, run_events = candidates[-1]
    return run_id, run_events


def _safe_data(event: dict[str, Any]) -> dict[str, Any]:
    data = event.get("data")
    return data if isinstance(data, dict) else {}


def _as_int(value: Any, default: int = 0) -> int:
    try:
        return int(value)
    except Exception:
        return default


def _as_float(value: Any, default: float = 0.0) -> float:
    try:
        return float(value)
    except Exception:
        return default


def _merge_task_summary(case: BenchmarkCaseResult, summary_event: dict[str, Any]) -> None:
    data = _safe_data(summary_event)
    case.timestamp = case.timestamp or parse_ts(summary_event)
    summary_status = normalize_status(summary_event.get("status"))
    if case.status == "unknown" and summary_status != "unknown":
        case.status = summary_status

    if data.get("attempts") is not None:
        case.attempts = max(case.attempts, _as_int(data.get("attempts"), 1))

    escalation_reason = data.get("escalation_reason")
    if escalation_reason:
        case.escalated = True
        case.escalation_reason = str(escalation_reason)

    token_usage = data.get("token_usage") if isinstance(data.get("token_usage"), dict) else {}
    input_tokens = max(
        case.input_tokens,
        _as_int(data.get("input_tokens")),
        _as_int(token_usage.get("input_tokens")),
        _as_int(token_usage.get("prompt_tokens")),
    )
    output_tokens = max(
        case.output_tokens,
        _as_int(data.get("output_tokens")),
        _as_int(token_usage.get("output_tokens")),
        _as_int(token_usage.get("completion_tokens")),
    )
    case.input_tokens = input_tokens
    case.output_tokens = output_tokens

    duration_candidates = [
        data.get("duration"),
        data.get("duration_seconds"),
    ]
    if isinstance(data.get("latency_breakdown_ms"), dict):
        duration_candidates.append(sum(_as_int(v) for v in data["latency_breakdown_ms"].values()) / 1000.0)
    normalized_durations = [_as_float(value) for value in duration_candidates if value is not None]
    if normalized_durations:
        case.duration = max(case.duration, *normalized_durations)

    if data.get("model") and not case.model:
        case.model = str(data.get("model"))
    if data.get("error") and not case.error:
        case.error = str(data.get("error"))

    summary_total = _as_int(data.get("token_total"))
    usage_total = _as_int(token_usage.get("total_tokens"))
    derived_total = input_tokens + output_tokens
    case.total_tokens = max(case.total_tokens, summary_total, usage_total, derived_total)


def classify_failure(case: BenchmarkCaseResult) -> str | None:
    if normalize_status(case.status) == "ok":
        return None

    err = f"{case.error or ''} {case.escalation_reason or ''}".lower()
    if "timeout" in err:
        return "timeout"
    if "rate limit" in err or "429" in err:
        return "provider_limit"
    if "tool" in err:
        return "tool_failure"
    if case.source_policy_blocked:
        return "policy_blocked"
    if case.escalated:
        return "escalated"
    if "halluc" in err:
        return "hallucination"
    if "route" in err or "routing" in err:
        return "routing_failure"
    return "unknown"


def reconstruct_run(
    run_id: str,
    run_events: list[dict[str, Any]],
    all_events: list[dict[str, Any]],
    total_lines: int,
    malformed: int,
) -> BenchmarkRun:
    events_by_run = group_events_by_run(all_events)
    case_map: dict[str, BenchmarkCaseResult] = {}
    benchmark_case_counts: Counter[str] = Counter()
    linked_summary_counts: Counter[str] = Counter()
    orphan_summary_events = 0
    suite_name = None

    for event in sorted(run_events, key=parse_ts):
        suite_name = suite_name or event_suite_name(event)
        event_type = str(event.get("event_type") or "")
        data = _safe_data(event)
        raw_case_id = str(data.get("case_id") or "").strip()
        case_id = _normalize_case_id(raw_case_id)

        if event_type != "benchmark_run_completed":
            continue
        if not case_id:
            continue

        benchmark_case_counts[case_id] += 1
        case = case_map.get(case_id)
        if case is None:
            case = BenchmarkCaseResult(case_id=case_id, status="unknown")
            case_map[case_id] = case

        case.status = normalize_status(event.get("status"))
        case.duration = max(case.duration, _as_float(data.get("duration")), _as_float(data.get("duration_seconds")))
        case.attempts = max(case.attempts, _as_int(data.get("attempts"), 1))
        case.model = str(data.get("model") or event.get("model") or case.model or "") or case.model
        case.timestamp = parse_ts(event)
        case.error = str(data.get("error") or case.error or "") or case.error
        case.case_run_id = str(data.get("case_run_id") or case.case_run_id or "") or case.case_run_id
        case.orchestration_path = str(data.get("orchestration_path") or case.orchestration_path or "") or case.orchestration_path
        case.total_tokens = max(case.total_tokens, _as_int(data.get("token_total")))

        if isinstance(data.get("source_policy"), dict):
            case.source_policy_blocked = bool(data["source_policy"].get("blocked"))

        if case.case_run_id and case.case_run_id in events_by_run:
            linked_events = [
                linked_event
                for linked_event in events_by_run[case.case_run_id]
                if str(linked_event.get("event_type") or "") == "task_run_summary"
            ]
            linked_summary_counts[case_id] = max(linked_summary_counts[case_id], len(linked_events))
            for summary_event in sorted(linked_events, key=parse_ts):
                _merge_task_summary(case, summary_event)
        else:
            linked_summary_counts.setdefault(case_id, 0)

    for event in run_events:
        if str(event.get("event_type") or "") != "task_run_summary":
            continue
        data = _safe_data(event)
        raw_case_id = str(data.get("case_id") or "").strip()
        case_id = _normalize_case_id(raw_case_id)
        if not case_id:
            orphan_summary_events += 1
            continue
        case = case_map.get(case_id)
        if case is None:
            case = BenchmarkCaseResult(case_id=case_id, status="unknown", timestamp=parse_ts(event))
            case_map[case_id] = case
        linked_summary_counts[case_id] += 1
        _merge_task_summary(case, event)

    for case in case_map.values():
        if case.total_tokens <= 0:
            case.total_tokens = case.input_tokens + case.output_tokens
        case.failure_mode = classify_failure(case)

    created_at = min((case.timestamp for case in case_map.values() if case.timestamp), default=datetime.now(tz=timezone.utc).isoformat())
    return BenchmarkRun(
        run_id=run_id,
        created_at=created_at,
        suite_name=suite_name,
        cases=sorted(case_map.values(), key=lambda case: case.case_id),
        trace_lines_read=total_lines,
        malformed_lines=malformed,
        orphan_summary_events=orphan_summary_events,
        benchmark_case_counts=dict(benchmark_case_counts),
        linked_summary_counts=dict(linked_summary_counts),
    )


def clamp(value: float, lo: float = 0.0, hi: float = 1.0) -> float:
    return max(lo, min(hi, value))


def percentile(values: list[float], p: float) -> float:
    if not values:
        return 0.0
    ordered = sorted(values)
    if len(ordered) == 1:
        return ordered[0]
    index = (len(ordered) - 1) * p
    lower = int(index)
    upper = min(lower + 1, len(ordered) - 1)
    frac = index - lower
    return ordered[lower] * (1 - frac) + ordered[upper] * frac


def compute_metrics(run: BenchmarkRun, config: Config, expected_case_ids: list[str] | None) -> dict[str, Any]:
    # Unique canonical cases (bench-* IDs, without ::rN inflation)
    canonical_case_ids: set[str] = {_normalize_case_id(case.case_id) for case in run.cases}
    expected_set = set(expected_case_ids or [])
    expected_cases = len(expected_set) if expected_set else config.expected_cases_default

    # Scope metrics to expected canonical suite IDs when manifest is provided.
    if expected_set:
        scoped_ids = sorted(canonical_case_ids & expected_set)
    else:
        scoped_ids = sorted(canonical_case_ids)
    total = len(scoped_ids)

    # Count passed/failed on canonical basis (if any repeat passes, the canonical case passes)
    case_best_status: dict[str, str] = {}
    for case in run.cases:
        canon = _normalize_case_id(case.case_id)
        if expected_set and canon not in expected_set:
            continue
        current = case_best_status.get(canon, "unknown")
        new_status = normalize_status(case.status)
        # Best status wins: ok > unknown > error
        status_rank = {"ok": 2, "unknown": 1, "error": 0}
        if status_rank.get(new_status, 0) > status_rank.get(current, 0):
            case_best_status[canon] = new_status

    passed = sum(1 for s in case_best_status.values() if s == "ok")
    # First-pass: cases where the FIRST attempt was ok
    first_pass_cases: set[str] = set()
    for case in run.cases:
        canon = _normalize_case_id(case.case_id)
        if expected_set and canon not in expected_set:
            continue
        if canon not in first_pass_cases and normalize_status(case.status) == "ok" and case.attempts <= 1:
            first_pass_cases.add(canon)
    first_pass = len(first_pass_cases)

    escalations = sum(1 for case in run.cases if case.escalated)
    total_tokens = sum(case.total_tokens for case in run.cases)

    durations = [case.duration for case in run.cases]
    avg_duration = mean(durations) if durations else 0.0
    p50_duration = percentile(durations, 0.50)
    p95_duration = percentile(durations, 0.95)

    pass_rate = passed / total if total else 0.0
    first_pass_success = first_pass / total if total else 0.0
    escalation_rate = escalations / total if total else 0.0
    # Coverage: expected canonical cases covered by canonical observed IDs.
    coverage = len(canonical_case_ids & expected_set) / expected_cases if expected_set and expected_cases else (1.0 if expected_cases else 0.0)

    norm_latency = clamp(avg_duration / config.latency_bad_threshold_sec) if config.latency_bad_threshold_sec > 0 else 1.0

    if total_tokens <= config.token_ideal_total:
        token_eff = 1.0
    elif total_tokens >= config.token_bad_total:
        token_eff = 0.0
    else:
        token_eff = 1.0 - (
            (total_tokens - config.token_ideal_total)
            / (config.token_bad_total - config.token_ideal_total)
        )

    score = (
        config.weights["pass_rate"] * pass_rate
        + config.weights["first_pass_success"] * first_pass_success
        + config.weights["non_escalation"] * (1 - escalation_rate)
        + config.weights["latency_efficiency"] * (1 - norm_latency)
        + config.weights["token_efficiency"] * token_eff
    )

    report_confidence = 1.0
    if coverage < 1.0:
        report_confidence -= 0.25
    if run.malformed_lines > 0:
        report_confidence -= min(0.25, run.malformed_lines * 0.01)
    if total < expected_cases:
        report_confidence -= 0.15
    if any(case.status == "unknown" for case in run.cases):
        report_confidence -= 0.10
    # Penalize for repeat inflation (many repeats of same case suggest instability)
    max_repeats = max(run.benchmark_case_counts.values()) if run.benchmark_case_counts else 1
    if max_repeats > 3:
        report_confidence -= 0.10
    report_confidence = clamp(report_confidence)

    failure_modes = Counter(case.failure_mode for case in run.cases if case.failure_mode)

    return {
        "run_id": run.run_id,
        "suite_name": run.suite_name,
        "created_at": run.created_at,
        "total_cases": total,
        "scoped_case_ids": scoped_ids,
        "expected_cases": expected_cases,
        "coverage": coverage,
        "passed": passed,
        "failed": total - passed,
        "escalations": escalations,
        "pass_rate": pass_rate,
        "first_pass_success": first_pass_success,
        "escalation_rate": escalation_rate,
        "avg_duration": avg_duration,
        "p50_duration": p50_duration,
        "p95_duration": p95_duration,
        "norm_latency": norm_latency,
        "total_tokens": total_tokens,
        "token_efficiency": token_eff,
        "score": score,
        "report_confidence": report_confidence,
        "failure_modes": dict(failure_modes),
    }


def _normalize_case_id(raw_id: str) -> str:
    """Strip repeat suffixes (::r1..rN) and provenance tags to get canonical case ID."""
    # Strip ::rN suffix (e.g. "bench-c1-config::r3" -> "bench-c1-config")
    normalized = raw_id.split("::")[0]
    return normalized.strip()


def _case_provenance(raw_id: str) -> str:
    """Classify case provenance: canonical, repeat, sample, or real-trace."""
    if raw_id.startswith("real-trace-"):
        return "real-trace"
    if "::" in raw_id:
        return "repeat"
    return "canonical"


def suite_diagnostics(run: BenchmarkRun, expected_case_ids: list[str] | None) -> dict[str, Any]:
    expected_set = set(expected_case_ids or [])

    found_canonical: set[str] = set()
    repeat_counts: Counter[str] = Counter()
    sample_cases: list[str] = []
    real_trace_cases: list[str] = []

    for case in run.cases:
        raw_id = case.case_id
        provenance = _case_provenance(raw_id)
        if provenance == "real-trace":
            real_trace_cases.append(raw_id)
        else:
            found_canonical.add(raw_id)
    for case_id, count in run.benchmark_case_counts.items():
        if count > 1:
            repeat_counts[case_id] = count

    # Check which canonical expected cases are actually covered
    missing_cases = sorted(expected_set - found_canonical) if expected_set else []
    unexpected_cases = sorted(found_canonical - expected_set) if expected_set else []

    duplicate_cases = sorted(repeat_counts.keys())
    duplicate_summary_cases = sorted(case_id for case_id, count in run.linked_summary_counts.items() if count > 1)

    return {
        "missing_cases": missing_cases,
        "unexpected_cases": unexpected_cases,
        "duplicate_cases": duplicate_cases,
        "duplicate_summaries": duplicate_summary_cases,
        "repeat_case_counts": dict(repeat_counts),
        "real_trace_cases": real_trace_cases,
        "sample_cases": sample_cases,
        "expected_case_ids": sorted(expected_set) if expected_set else [],
        "found_canonical_ids": sorted(found_canonical),
    }


def detect_anomalies(run: BenchmarkRun, metrics: dict[str, Any], config: Config, suite_diag: dict[str, Any]) -> list[dict[str, Any]]:
    anomalies: list[dict[str, Any]] = []

    def add(severity: str, kind: str, message: str) -> None:
        anomalies.append({"severity": severity, "kind": kind, "message": message})

    if suite_diag["missing_cases"]:
        add("high", "missing_cases", f"Missing expected cases: {suite_diag['missing_cases']}")
    if suite_diag["unexpected_cases"]:
        add("medium", "unexpected_cases", f"Unexpected cases present: {suite_diag['unexpected_cases']}")
    if suite_diag["duplicate_cases"]:
        add("high", "duplicate_cases", f"Duplicate case IDs found: {suite_diag['duplicate_cases']}")
    if suite_diag["duplicate_summaries"]:
        add("medium", "duplicate_summaries", f"Multiple task summaries linked to cases: {suite_diag['duplicate_summaries']}")
    if run.malformed_lines:
        add("medium", "malformed_trace", f"Malformed trace lines: {run.malformed_lines}")
    if metrics["pass_rate"] < 0.75:
        add("high", "low_pass_rate", f"Pass rate is low: {metrics['pass_rate']:.2f}")
    if metrics["escalation_rate"] > 0.25:
        add("medium", "high_escalation_rate", f"Escalation rate is high: {metrics['escalation_rate']:.2f}")
    if metrics["avg_duration"] > config.latency_warn_threshold_sec:
        add("medium", "high_latency", f"Average duration is elevated: {metrics['avg_duration']:.2f}s")
    if metrics["p95_duration"] > config.latency_bad_threshold_sec:
        add("high", "tail_latency", f"P95 duration is too high: {metrics['p95_duration']:.2f}s")
    for case in run.cases:
        if case.status == "unknown":
            add("medium", "unknown_status", f"Case {case.case_id} has unknown status.")

    return anomalies


def load_history(path: Path) -> list[dict[str, Any]]:
    history = load_json(path, [])
    return history if isinstance(history, list) else []


def save_history(path: Path, entry: dict[str, Any]) -> list[dict[str, Any]]:
    history = [row for row in load_history(path) if isinstance(row, dict) and row.get("run_id") != entry.get("run_id")]
    history.append(entry)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(history, indent=2, ensure_ascii=False), encoding="utf-8")
    return history


def compute_trend(history: list[dict[str, Any]], current: dict[str, Any]) -> dict[str, float | None]:
    if len(history) < 2:
        return {"score_delta": None, "pass_rate_delta": None, "escalation_rate_delta": None}
    previous = history[-2]
    return {
        "score_delta": current["score"] - float(previous.get("score", 0.0)),
        "pass_rate_delta": current["pass_rate"] - float(previous.get("pass_rate", 0.0)),
        "escalation_rate_delta": current["escalation_rate"] - float(previous.get("escalation_rate", 0.0)),
    }


def reliability_band(score: float) -> str:
    if score >= 0.90:
        return "Excellent"
    if score >= 0.80:
        return "Strong"
    if score >= 0.65:
        return "Acceptable"
    if score >= 0.50:
        return "Fragile"
    return "Poor"


def render_markdown(
    run: BenchmarkRun,
    metrics: dict[str, Any],
    trend: dict[str, Any],
    anomalies: list[dict[str, Any]],
    suite_diag: dict[str, Any],
) -> str:
    now_str = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    lines: list[str] = [
        f"# Benchmark Report: {now_str}",
        "",
        "## Summary",
        f"- **Run ID**: `{metrics['run_id']}`",
        f"- **Suite**: `{metrics['suite_name'] or 'unknown'}`",
        f"- **Composite Score**: {metrics['score']:.3f} ({reliability_band(metrics['score'])})",
        f"- **Report Confidence**: {metrics['report_confidence']:.2f}",
        f"- **Pass Rate**: {metrics['pass_rate'] * 100:.1f}% ({metrics['passed']}/{metrics['total_cases']})",
        f"- **First-Pass Success**: {metrics['first_pass_success'] * 100:.1f}%",
        f"- **Escalation Rate**: {metrics['escalation_rate'] * 100:.1f}%",
        f"- **Coverage**: {metrics['coverage'] * 100:.1f}% ({metrics['total_cases']}/{metrics['expected_cases']})",
        "",
        "## Performance",
        f"- **Average Duration**: {metrics['avg_duration']:.2f}s",
        f"- **P50 Duration**: {metrics['p50_duration']:.2f}s",
        f"- **P95 Duration**: {metrics['p95_duration']:.2f}s",
        f"- **Total Tokens**: {metrics['total_tokens']}",
        f"- **Token Efficiency**: {metrics['token_efficiency']:.2f}",
        "",
        "## Trend vs Previous Run",
    ]

    if trend["score_delta"] is None:
        lines.append("- No previous run available.")
    else:
        lines.extend(
            [
                f"- **Score Δ**: {trend['score_delta']:+.3f}",
                f"- **Pass Rate Δ**: {trend['pass_rate_delta']:+.3f}",
                f"- **Escalation Rate Δ**: {trend['escalation_rate_delta']:+.3f}",
            ]
        )

    lines.extend(
        [
            "",
            "## Suite Diagnostics",
            f"- **Missing Cases**: {suite_diag['missing_cases'] or 'None'}",
            f"- **Unexpected Cases**: {suite_diag['unexpected_cases'] or 'None'}",
            f"- **Duplicate Cases**: {suite_diag['duplicate_cases'] or 'None'}",
            f"- **Duplicate Summaries**: {suite_diag['duplicate_summaries'] or 'None'}",
            "",
            "## Failure Taxonomy",
        ]
    )

    if metrics["failure_modes"]:
        for mode, count in metrics["failure_modes"].items():
            lines.append(f"- **{mode}**: {count}")
    else:
        lines.append("- None")

    lines.extend(["", "## Results by Case"])
    for case in run.cases:
        lines.append(
            f"- **{case.case_id}**: {case.status} | duration={case.duration:.2f}s | "
            f"attempts={case.attempts} | escalated={case.escalated} | "
            f"tokens={case.total_tokens} | failure_mode={case.failure_mode or 'none'}"
        )

    lines.extend(["", "## Anomalies"])
    if anomalies:
        for anomaly in anomalies:
            lines.append(f"- **{anomaly['severity']}** / `{anomaly['kind']}`: {anomaly['message']}")
    else:
        lines.append("- None detected.")

    lines.extend(
        [
            "",
            "## Trace Quality",
            f"- **Lines Read**: {run.trace_lines_read}",
            f"- **Malformed Lines**: {run.malformed_lines}",
            f"- **Orphan Summary Events**: {run.orphan_summary_events}",
            "",
            "## Recommendations",
        ]
    )

    recommendations: list[str] = []
    if suite_diag["missing_cases"]:
        recommendations.append("Repair suite completeness before trusting long-term trends.")
    if metrics["pass_rate"] < 1.0:
        recommendations.append("Audit failing cases and tag each with a stable failure taxonomy.")
    if metrics["first_pass_success"] < 1.0:
        recommendations.append("Reduce retries by improving first-model routing and prompt compression.")
    if metrics["escalation_rate"] > 0:
        recommendations.append("Separate safety escalations from avoidable quality escalations.")
    if metrics["token_efficiency"] < 0.7:
        recommendations.append("Reduce token use by shrinking context or improving retrieval precision.")
    if metrics["p95_duration"] > 20:
        recommendations.append("Investigate tail latency; average latency alone is hiding slow cases.")
    if metrics["report_confidence"] < 0.8:
        recommendations.append("Treat this report as partially degraded due to data quality or incomplete coverage.")
    if not recommendations:
        recommendations.append("Run a larger suite and compare trends over 7-14 runs.")

    for recommendation in recommendations:
        lines.append(f"- {recommendation}")

    return "\n".join(lines) + "\n"


def build_json_report(
    run: BenchmarkRun,
    metrics: dict[str, Any],
    trend: dict[str, Any],
    anomalies: list[dict[str, Any]],
    suite_diag: dict[str, Any],
) -> dict[str, Any]:
    return {
        "generated_at": datetime.now(tz=timezone.utc).isoformat(),
        "status": "unknown",
        "suite_name": run.suite_name,
        "run_id": run.run_id,
        "score": metrics["score"],
        "pass_rate": metrics["pass_rate"],
        "report_confidence": metrics["report_confidence"],
        "coverage": metrics["coverage"],
        "total_cases": metrics["total_cases"],
        "expected_cases": metrics["expected_cases"],
        "run": {
            "run_id": run.run_id,
            "created_at": run.created_at,
            "suite_name": run.suite_name,
            "trace_lines_read": run.trace_lines_read,
            "malformed_lines": run.malformed_lines,
            "orphan_summary_events": run.orphan_summary_events,
            "benchmark_case_counts": run.benchmark_case_counts,
            "linked_summary_counts": run.linked_summary_counts,
        },
        "metrics": metrics,
        "trend": trend,
        "suite_diagnostics": suite_diag,
        "anomalies": anomalies,
        "cases": [asdict(case) for case in run.cases],
    }


def _resolve_gate_thresholds(args: argparse.Namespace, config: Config) -> dict[str, float]:
    thresholds = dict(config.gate_thresholds)
    if args.min_score is not None:
        thresholds["score_min"] = float(args.min_score)
    if args.min_pass_rate is not None:
        thresholds["pass_rate_min"] = float(args.min_pass_rate)
    if args.max_p95 is not None:
        thresholds["p95_duration_max"] = float(args.max_p95)
    if args.min_report_confidence is not None:
        thresholds["report_confidence_min"] = float(args.min_report_confidence)
    return thresholds


def evaluate_gate(metrics: dict[str, Any], thresholds: dict[str, float], suite_diag: dict[str, Any] | None = None) -> dict[str, Any]:
    checks = [
        {
            "metric": "score",
            "value": float(metrics.get("score", 0.0)),
            "op": ">=",
            "threshold": float(thresholds["score_min"]),
        },
        {
            "metric": "pass_rate",
            "value": float(metrics.get("pass_rate", 0.0)),
            "op": ">=",
            "threshold": float(thresholds["pass_rate_min"]),
        },
        {
            "metric": "p95_duration",
            "value": float(metrics.get("p95_duration", 0.0)),
            "op": "<=",
            "threshold": float(thresholds["p95_duration_max"]),
        },
        {
            "metric": "report_confidence",
            "value": float(metrics.get("report_confidence", 0.0)),
            "op": ">=",
            "threshold": float(thresholds["report_confidence_min"]),
        },
    ]

    # CRITICAL: Gate fails если canonical coverage = 0 (audit finding RC-7)
    # Even if score/pass_rate pass, benchmark is untrustworthy without expected cases.
    coverage = float(metrics.get("coverage", 0.0))
    if coverage <= 0.0:
        checks.insert(0, {
            "metric": "canonical_coverage",
            "value": coverage,
            "op": ">",
            "threshold": 0.0,
            "status": "fail",
        })
    else:
        checks.insert(0, {
            "metric": "canonical_coverage",
            "value": coverage,
            "op": ">",
            "threshold": 0.0,
            "status": "pass",
        })

    for check in checks:
        if "status" in check:
            continue  # Already set (canonical_coverage)
        if check["op"] == ">=":
            check["status"] = "pass" if check["value"] >= check["threshold"] else "fail"
        else:
            check["status"] = "pass" if check["value"] <= check["threshold"] else "fail"

    failed = [check["metric"] for check in checks if check["status"] != "pass"]

    # Additional gate blocks: canonical suite integrity must be intact.
    if suite_diag and suite_diag.get("missing_cases"):
        if "canonical_coverage" not in failed:
            failed.append("canonical_coverage")
    if suite_diag and suite_diag.get("unexpected_cases"):
        failed.append("unexpected_cases")
    if suite_diag and suite_diag.get("duplicate_cases"):
        failed.append("duplicate_cases")
    if suite_diag and suite_diag.get("real_trace_cases"):
        failed.append("real_trace_case_mix")

    return {
        "status": "pass" if not failed else "fail",
        "failed_metrics": failed,
        "thresholds": thresholds,
        "checks": checks,
    }


def _resolve_manifest_path(args: argparse.Namespace, repo_root: Path) -> Path | None:
    if args.suite_manifest:
        candidate = Path(args.suite_manifest).resolve()
        try:
            candidate.relative_to(repo_root.resolve())
        except ValueError:
            raise ValueError(
                f"--suite-manifest path traversal rejected: '{args.suite_manifest}' "
                f"resolves outside repo_root '{repo_root}'"
            )
        return candidate
    default_manifest = repo_root / "configs" / "tooling" / "suite_manifest.json"
    if default_manifest.exists():
        return default_manifest
    fallback_suite = repo_root / "configs" / "tooling" / "benchmark_suite.json"
    return fallback_suite if fallback_suite.exists() else None


def main(argv: Sequence[str] | None = None) -> int:
    args = parse_args(argv)
    setup_logging(args.verbose)

    repo_root = Path(args.repo_root).resolve() if args.repo_root else Path(os.getenv("AGENT_OS_REPO_ROOT", repo_root_from_script())).resolve()
    config_path = Path(args.config).resolve() if args.config else None
    config = load_config(config_path, repo_root=repo_root)

    manifest_path = _resolve_manifest_path(args, repo_root)
    if manifest_path and not manifest_path.is_absolute():
        manifest_path = repo_root / manifest_path
    manifest = load_suite_manifest(manifest_path)
    expected_case_ids = manifest.get("expected_case_ids") if manifest else None

    config.docs_dir.mkdir(parents=True, exist_ok=True)
    reports_dir = config.docs_dir / config.reports_subdir
    reports_dir.mkdir(parents=True, exist_ok=True)

    events, total_lines, malformed = safe_jsonl_read(config.trace_file)
    grouped = group_events_by_run(events)
    run_id, run_events = select_run(grouped, args.run_id)
    run = reconstruct_run(run_id, run_events, events, total_lines, malformed)
    if manifest and not run.suite_name:
        run.suite_name = manifest.get("suite_name")

    metrics = compute_metrics(run, config, expected_case_ids)
    suite_diag = suite_diagnostics(run, expected_case_ids)
    anomalies = detect_anomalies(run, metrics, config, suite_diag)

    history_entry = {
        "date": datetime.now(tz=timezone.utc).isoformat(),
        "run_id": metrics["run_id"],
        "suite_name": metrics["suite_name"],
        "score": metrics["score"],
        "pass_rate": metrics["pass_rate"],
        "first_pass_success": metrics["first_pass_success"],
        "escalation_rate": metrics["escalation_rate"],
        "avg_duration": metrics["avg_duration"],
        "p95_duration": metrics["p95_duration"],
        "token_efficiency": metrics["token_efficiency"],
        "coverage": metrics["coverage"],
        "report_confidence": metrics["report_confidence"],
    }

    history_path = config.docs_dir / config.history_file
    history = save_history(history_path, history_entry)
    trend = compute_trend(history, history_entry)

    gate_thresholds = _resolve_gate_thresholds(args, config)
    gate = evaluate_gate(metrics, gate_thresholds, suite_diag)
    json_report = build_json_report(run, metrics, trend, anomalies, suite_diag)
    json_report["gate"] = gate
    json_report["status"] = "ok" if gate["status"] == "pass" else "warn"

    latest_json_path = config.docs_dir / config.latest_json_file
    latest_json_path.write_text(json.dumps(json_report, indent=2, ensure_ascii=False), encoding="utf-8")

    anomalies_path = config.docs_dir / config.anomalies_file
    anomalies_path.write_text(json.dumps(anomalies, indent=2, ensure_ascii=False), encoding="utf-8")
    gate_path = config.docs_dir / config.gate_file
    gate_path.write_text(json.dumps(gate, indent=2, ensure_ascii=False), encoding="utf-8")

    if not args.json_only:
        markdown_report = render_markdown(run, metrics, trend, anomalies, suite_diag)
        latest_md_path = config.docs_dir / config.latest_md_file
        latest_md_path.write_text(markdown_report, encoding="utf-8")

        report_path = reports_dir / f"benchmark_{datetime.now().strftime('%Y%m%d_%H%M%S')}.md"
        report_path.write_text(markdown_report, encoding="utf-8")
        LOG.info("Markdown report written to %s", report_path)

    LOG.info("Latest JSON report written to %s", latest_json_path)
    LOG.info("Anomalies written to %s", anomalies_path)
    LOG.info("Gate status written to %s", gate_path)
    if args.strict and gate["status"] != "pass":
        LOG.error("Strict gate failed: %s", gate["failed_metrics"])
        return 2
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
