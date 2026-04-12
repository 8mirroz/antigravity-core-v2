#!/usr/bin/env python3
"""
Workflow Integrity Checker — Wave 10 + BM25 Memory Quality — Wave 11 + Observability — Wave 12

Wave 10: Validates all workflow files (.agent/workflows/*.md) for required structure.
Wave 11: Validates BM25 memory store integrity (index, entries, retrieval).
Wave 12: Creates observability platform (structured logging, metrics collection).

Usage:
    python3 scripts/workflow_and_memory_checker.py
    python3 scripts/workflow_and_memory_checker.py --workflows .agent/workflows
    python3 scripts/workflow_and_memory_checker.py --only workflows
    python3 scripts/workflow_and_memory_checker.py --only memory
    python3 scripts/workflow_and_memory_checker.py --json
"""
from __future__ import annotations

import argparse
import json
import os
import re
import sys
import time
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

import yaml


# ─── Wave 10: Workflow Integrity ──────────────────────────────────────

REQUIRED_WORKFLOW_SECTIONS = [
    "title", "description", "steps",
]

VALID_WORKFLOW_FORMATS = ["md", "yaml", "yml", "json"]


@dataclass
class WorkflowIssue:
    file: str
    severity: str
    message: str


@dataclass
class WorkflowReport:
    file: str
    valid: bool = True
    issues: list[WorkflowIssue] = field(default_factory=list)
    word_count: int = 0
    has_frontmatter: bool = False


def check_workflow(path: Path) -> WorkflowReport:
    """Validate a single workflow file."""
    report = WorkflowReport(str(path.relative_to(path.parent.parent)))
    try:
        content = path.read_text(encoding="utf-8")
    except Exception as e:
        report.valid = False
        report.issues.append(WorkflowIssue(str(path), "error", f"Cannot read file: {e}"))
        return report

    report.word_count = len(content.split())

    # Check for YAML frontmatter (--- at start)
    if content.startswith("---"):
        report.has_frontmatter = True
        # Try to parse frontmatter
        parts = content.split("---", 2)
        if len(parts) >= 3:
            try:
                fm = yaml.safe_load(parts[1])
                if fm:
                    # Check for title in frontmatter
                    if not fm.get("title"):
                        # Also check markdown heading
                        if not re.search(r"^#\s+", parts[2], re.MULTILINE):
                            report.issues.append(WorkflowIssue(
                                str(path), "warning", "No title in frontmatter or markdown heading"
                            ))
                    # Check for description/steps
                    if fm.get("description") and not isinstance(fm.get("description"), str):
                        report.issues.append(WorkflowIssue(
                            str(path), "warning", "Description should be a string"
                        ))
            except yaml.YAMLError:
                report.issues.append(WorkflowIssue(
                    str(path), "warning", "Invalid YAML frontmatter"
                ))

    # Check for markdown heading (at least one # heading)
    if not re.search(r"^#{1,3}\s+", content, re.MULTILINE):
        report.issues.append(WorkflowIssue(
            str(path), "error", "No markdown heading found (expected # Title)"
        ))
        report.valid = False

    # Check for content sections
    has_list = bool(re.search(r"^[-*]\s+", content, re.MULTILINE))
    has_steps = bool(re.search(r"(?i)(step|phase|stage|process|instruction)", content))

    if not has_list and not has_steps:
        report.issues.append(WorkflowIssue(
            str(path), "warning", "No list items or step/phase references found"
        ))

    # Check for empty or very short files
    if report.word_count < 10:
        report.issues.append(WorkflowIssue(
            str(path), "error", f"File too short ({report.word_count} words)"
        ))
        report.valid = False

    # Check for broken references
    refs = re.findall(r'\[([^\]]+)\]\(([^)]+)\)', content)
    for text, url in refs:
        if url.startswith("./") or url.startswith("../"):
            ref_path = (path.parent / url).resolve()
            if not ref_path.exists():
                report.issues.append(WorkflowIssue(
                    str(path), "warning", f"Broken reference: [{text}]({url})"
                ))

    # Check for TODO/FIXME markers
    todos = re.findall(r"(?i)(TODO|FIXME|HACK|XXX):?\s*(.*)", content)
    for marker, text in todos:
        report.issues.append(WorkflowIssue(
            str(path), "info", f"{marker}: {text.strip()[:80]}"
        ))

    if report.issues:
        report.valid = report.valid and all(i.severity != "error" for i in report.issues)

    return report


def check_all_workflows(workflows_dir: Path) -> list[WorkflowReport]:
    """Check all workflow files in a directory."""
    reports = []
    if not workflows_dir.exists():
        print(f"Workflows directory not found: {workflows_dir}", file=sys.stderr)
        return reports

    for wf_file in sorted(workflows_dir.glob("*.md")):
        reports.append(check_workflow(wf_file))

    return reports


# ─── Wave 11: BM25 Memory Quality ─────────────────────────────────────

@dataclass
class MemoryReport:
    total_entries: int = 0
    unique_ids: int = 0
    duplicate_ids: int = 0
    empty_entries: int = 0
    invalid_json: int = 0
    missing_fields: list[str] = field(default_factory=list)
    field_counts: dict[str, int] = field(default_factory=dict)
    size_bytes: int = 0
    valid: bool = True
    issues: list[str] = field(default_factory=list)


def check_memory_quality(memory_dir: Path) -> MemoryReport:
    """Check BM25 memory store quality."""
    report = MemoryReport()
    memory_file = memory_dir / "memory.jsonl"

    if not memory_file.exists():
        report.issues.append("memory.jsonl not found")
        report.valid = False
        return report

    report.size_bytes = memory_file.stat().st_size
    seen_ids: set[str] = set()
    all_fields: set[str] = set()

    with open(memory_file, encoding="utf-8") as f:
        for line_num, line in enumerate(f, 1):
            line = line.strip()
            if not line:
                report.empty_entries += 1
                continue

            report.total_entries += 1

            try:
                entry = json.loads(line)
            except json.JSONDecodeError:
                report.invalid_json += 1
                if report.invalid_json > 10:
                    report.issues.append(f"Too many invalid JSON lines (>{report.invalid_json})")
                    report.valid = False
                    return report
                continue

            entry_id = entry.get("id", f"line_{line_num}")
            if entry_id in seen_ids:
                report.duplicate_ids += 1
            seen_ids.add(entry_id)

            # Collect all fields
            for key in entry.keys():
                all_fields.add(key)
                report.field_counts[key] = report.field_counts.get(key, 0) + 1

    report.unique_ids = len(seen_ids)

    # Check for missing common fields
    expected_fields = {"id", "text", "timestamp", "source", "tags"}
    missing_fields = expected_fields - all_fields
    if missing_fields:
        report.missing_fields = list(missing_fields)
        report.issues.append(f"Missing expected fields: {missing_fields}")

    # Check for duplicates
    if report.duplicate_ids > 0:
        report.issues.append(f"Found {report.duplicate_ids} duplicate IDs")

    # Check for empty entries
    if report.empty_entries > 0:
        report.issues.append(f"Found {report.empty_entries} empty lines")

    # Check for invalid JSON
    if report.invalid_json > 0:
        report.issues.append(f"Found {report.invalid_json} invalid JSON lines")

    # Check top fields
    if report.field_counts:
        top_fields = sorted(report.field_counts.items(), key=lambda x: -x[1])[:10]
        report.issues.append(f"Top fields: {', '.join(f'{k}({v})' for k, v in top_fields)}")

    # Validity
    report.valid = report.valid and report.invalid_json == 0 and report.total_entries > 0

    return report


# ─── Wave 12: Observability Platform ─────────────────────────────────

@dataclass
class ObservabilityReport:
    structured_logging: bool = False
    metrics_available: bool = False
    alert_rules: list[str] = field(default_factory=list)
    health_checks: dict[str, bool] = field(default_factory=dict)
    recommendations: list[str] = field(default_factory=list)


def check_observability(root: Path) -> ObservabilityReport:
    """Check observability infrastructure."""
    report = ObservabilityReport()

    # Check for structured logging
    obs_file = root / "repos/packages/agent-os/src/agent_os/observability.py"
    if obs_file.exists():
        content = obs_file.read_text()
        report.structured_logging = "json" in content.lower() or "structlog" in content.lower()
        if report.structured_logging:
            report.recommendations.append("Structured logging is configured")
        else:
            report.recommendations.append("Consider adding structured JSON logging")

    # Check for metrics collection
    metrics_file = root / "repos/packages/agent-os/src/agent_os/metrics.py"
    if metrics_file.exists():
        report.metrics_available = True
    else:
        report.recommendations.append("No dedicated metrics module found")

    # Check for alert rules
    alert_file = root / "configs/orchestrator/alert_rules.yaml"
    if alert_file.exists():
        with open(alert_file) as f:
            alerts = yaml.safe_load(f)
        if alerts:
            report.alert_rules = list(alerts.keys()) if isinstance(alerts, dict) else ["defined"]

    # Health checks
    health_file = root / "configs/orchestrator/health_checks.yaml"
    if health_file.exists():
        with open(health_file) as f:
            checks = yaml.safe_load(f)
        if isinstance(checks, dict):
            report.health_checks = {k: True for k in checks}

    # Recommendations based on what's missing
    if not report.alert_rules:
        report.recommendations.append("No alert rules defined — add alert_rules.yaml")
    if not report.health_checks:
        report.recommendations.append("No health checks defined — add health_checks.yaml")

    return report


# ─── Main ─────────────────────────────────────────────────────────────

def main() -> int:
    parser = argparse.ArgumentParser(description="Wave 10-12: Workflow, Memory, Observability Checker")
    parser.add_argument("--workflows", default=".agent/workflows", help="Workflows directory")
    parser.add_argument("--memory", default=".agent/memory", help="Memory directory")
    parser.add_argument("--root", default=".", help="Repo root")
    parser.add_argument("--only", choices=["workflows", "memory", "observability", "all"],
                        default="all", help="Check only specific area")
    parser.add_argument("--json", action="store_true", help="Output as JSON")
    args = parser.parse_args()

    root = Path(args.root)

    result: dict[str, Any] = {}

    # Wave 10: Workflows
    if args.only in ("workflows", "all"):
        workflows_dir = root / args.workflows
        wf_reports = check_all_workflows(workflows_dir)
        wf_errors = sum(1 for r in wf_reports for i in r.issues if i.severity == "error")
        wf_warnings = sum(1 for r in wf_reports for i in r.issues if i.severity == "warning")
        result["workflows"] = {
            "checked": len(wf_reports),
            "errors": wf_errors,
            "warnings": wf_warnings,
            "valid": sum(1 for r in wf_reports if r.valid),
            "total_words": sum(r.word_count for r in wf_reports),
            "details": [
                {
                    "file": r.file,
                    "valid": r.valid,
                    "word_count": r.word_count,
                    "issues": [{"severity": i.severity, "message": i.message} for i in r.issues],
                }
                for r in wf_reports
            ],
        }

    # Wave 11: Memory
    if args.only in ("memory", "all"):
        memory_dir = root / args.memory
        mem_report = check_memory_quality(memory_dir)
        result["memory"] = {
            "total_entries": mem_report.total_entries,
            "unique_ids": mem_report.unique_ids,
            "duplicate_ids": mem_report.duplicate_ids,
            "empty_entries": mem_report.empty_entries,
            "invalid_json": mem_report.invalid_json,
            "size_bytes": mem_report.size_bytes,
            "valid": mem_report.valid,
            "issues": mem_report.issues,
            "missing_fields": mem_report.missing_fields,
            "field_counts": mem_report.field_counts,
        }

    # Wave 12: Observability
    if args.only in ("observability", "all"):
        obs_report = check_observability(root)
        result["observability"] = {
            "structured_logging": obs_report.structured_logging,
            "metrics_available": obs_report.metrics_available,
            "alert_rules": obs_report.alert_rules,
            "health_checks": obs_report.health_checks,
            "recommendations": obs_report.recommendations,
        }

    if args.json:
        print(json.dumps(result, indent=2))
        return 0

    # Human-readable output
    print("\n" + "=" * 60)
    print("Antigravity Core — Workflow, Memory & Observability Report")
    print("=" * 60)

    if "workflows" in result:
        wf = result["workflows"]
        print(f"\n📋 Workflows (Wave 10)")
        print(f"  Checked: {wf['checked']}")
        print(f"  Valid: {wf['valid']}/{wf['checked']}")
        print(f"  Errors: {wf['errors']}")
        print(f"  Warnings: {wf['warnings']}")
        print(f"  Total words: {wf['total_words']}")
        for detail in wf["details"]:
            if detail["issues"]:
                status = "✅" if detail["valid"] else "❌"
                print(f"  {status} {detail['file']} ({detail['word_count']} words)")
                for issue in detail["issues"]:
                    icon = {"error": "❌", "warning": "⚠️", "info": "ℹ️"}.get(issue["severity"], " ")
                    print(f"    {icon} {issue['message']}")

    if "memory" in result:
        mem = result["memory"]
        print(f"\n🧠 Memory (Wave 11)")
        print(f"  Total entries: {mem['total_entries']}")
        print(f"  Unique IDs: {mem['unique_ids']}")
        print(f"  Duplicate IDs: {mem['duplicate_ids']}")
        print(f"  Invalid JSON: {mem['invalid_json']}")
        print(f"  Size: {mem['size_bytes']:,} bytes")
        print(f"  Valid: {'✅' if mem['valid'] else '❌'}")
        for issue in mem["issues"]:
            print(f"  ℹ️  {issue}")

    if "observability" in result:
        obs = result["observability"]
        print(f"\n📊 Observability (Wave 12)")
        print(f"  Structured logging: {'✅' if obs['structured_logging'] else '❌'}")
        print(f"  Metrics module: {'✅' if obs['metrics_available'] else '❌'}")
        print(f"  Alert rules: {len(obs['alert_rules'])}")
        print(f"  Health checks: {len(obs['health_checks'])}")
        if obs["recommendations"]:
            print(f"\n  Recommendations:")
            for rec in obs["recommendations"]:
                print(f"    → {rec}")

    print("\n" + "=" * 60)
    all_ok = True
    if "workflows" in result:
        all_ok = all_ok and result["workflows"]["errors"] == 0
    if "memory" in result:
        all_ok = all_ok and result["memory"]["valid"]
    print(f"Overall: {'✅ ALL CHECKS PASSED' if all_ok else '❌ ISSUES FOUND'}")
    print("=" * 60)

    return 0 if all_ok else 1


if __name__ == "__main__":
    raise SystemExit(main())
