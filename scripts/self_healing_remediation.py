#!/usr/bin/env python3
"""
Self-Healing Remediation Engine — Wave 13

Automatically detects and remediates common issues:
1. Kill switch active → offers to disable if stale
2. Orphan evolution process → cleans up stale PID
3. Expired promotion window → auto-disables
4. Stale attempt artifacts → offers cleanup
5. Missing directories → creates them

Usage:
    python3 scripts/self_healing_remediation.py --dry-run
    python3 scripts/self_healing_remediation.py --auto
"""
from __future__ import annotations

import argparse
import datetime as dt
import json
import os
import signal
import sys
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any


ROOT = Path(__file__).resolve().parents[1]
EVOLUTION_DIR = ROOT / ".agent" / "evolution"
PROMOTION_STATE_FILE = EVOLUTION_DIR / "promotion_state.json"
KILL_SWITCH_FILE = EVOLUTION_DIR / "KILL_SWITCH"
PID_FILE = EVOLUTION_DIR / "evolutionctl.pid"
HERMES_ZERA_PROFILE = Path.home() / ".hermes" / "profiles" / "zera"
SNAPSHOT_ROOT = Path.home() / ".hermes" / "profiles" / ".backups" / "zera-promote-snapshots"
ARTIFACT_BASE = ROOT / "docs" / "remediation" / "hermes-zera" / "2026-04-11__zera-agent-os-rebuild" / "artifacts" / "wave4"


@dataclass
class Issue:
    name: str
    severity: str  # "critical", "warning", "info"
    description: str
    remediation: str
    auto_fixable: bool = False
    fixed: bool = False


def read_json(path: Path) -> dict[str, Any]:
    if not path.exists():
        return {}
    return json.loads(path.read_text(encoding="utf-8"))


def write_json(path: Path, payload: dict[str, Any]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(payload, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def process_alive(pid: int) -> bool:
    if pid <= 0:
        return False
    try:
        os.kill(pid, 0)
        return True
    except ProcessLookupError:
        return False
    except PermissionError:
        return True


def check_orphan_process() -> Issue | None:
    """Check for orphan evolution loop process."""
    if not PID_FILE.exists():
        return None

    try:
        pid = int(PID_FILE.read_text().strip())
    except ValueError:
        return Issue(
            name="invalid_pid_file",
            severity="warning",
            description=f"PID file contains invalid content: {PID_FILE}",
            remediation="Remove stale PID file",
            auto_fixable=True,
        )

    if not process_alive(pid):
        return Issue(
            name="orphan_process",
            severity="critical",
            description=f"Evolution loop PID {pid} is dead but PID file exists",
            remediation="Remove stale PID file",
            auto_fixable=True,
        )

    return None


def check_expired_promotion() -> Issue | None:
    """Check for expired promotion window."""
    pstate = read_json(PROMOTION_STATE_FILE)
    promotion = pstate.get("promotion", {})

    if not promotion.get("enabled"):
        return None

    expires_at = promotion.get("expires_at")
    if not expires_at:
        return None

    try:
        expiry = dt.datetime.fromisoformat(expires_at)
        now = dt.datetime.now(dt.timezone.utc)
        if now > expiry:
            age_minutes = (now - expiry).total_seconds() / 60
            return Issue(
                name="expired_promotion",
                severity="critical",
                description=f"Promotion expired {age_minutes:.0f}m ago but still enabled",
                remediation="Disable expired promotion window",
                auto_fixable=True,
            )
    except (ValueError, TypeError):
        return Issue(
            name="invalid_expiry",
            severity="warning",
            description=f"Invalid expires_at: {expires_at}",
            remediation="Fix or remove expires_at",
            auto_fixable=False,
        )

    return None


def check_stale_kill_switch() -> Issue | None:
    """Check if kill switch has been active for too long."""
    if not KILL_SWITCH_FILE.exists():
        return None

    try:
        age_hours = (dt.datetime.now(dt.timezone.utc) - dt.datetime.fromtimestamp(
            KILL_SWITCH_FILE.stat().st_mtime, tz=dt.timezone.utc
        )).total_seconds() / 3600

        if age_hours > 24:
            return Issue(
                name="stale_kill_switch",
                severity="warning",
                description=f"Kill switch active for {age_hours:.0f} hours",
                remediation=f"Remove kill switch if no longer needed: {KILL_SWITCH_FILE}",
                auto_fixable=True,
            )
    except Exception:
        pass

    return None


def check_missing_directories() -> list[Issue]:
    """Check for required directories that are missing."""
    issues = []
    required_dirs = [
        EVOLUTION_DIR,
        SNAPSHOT_ROOT,
        ARTIFACT_BASE,
    ]

    for d in required_dirs:
        if not d.exists():
            issues.append(Issue(
                name=f"missing_directory_{d.name}",
                severity="warning",
                description=f"Required directory missing: {d}",
                remediation=f"Create directory: {d}",
                auto_fixable=True,
            ))

    return issues


def check_stale_artifacts(max_age_days: int = 30) -> list[Issue]:
    """Check for stale attempt artifacts."""
    issues = []
    if not ARTIFACT_BASE.exists():
        return issues

    cutoff = dt.datetime.now(dt.timezone.utc) - dt.timedelta(days=max_age_days)

    for attempt_dir in ARTIFACT_BASE.iterdir():
        if not attempt_dir.is_dir():
            continue
        try:
            age = dt.datetime.fromtimestamp(
                attempt_dir.stat().st_mtime, tz=dt.timezone.utc
            )
            if age < cutoff:
                issues.append(Issue(
                    name=f"stale_artifact_{attempt_dir.name}",
                    severity="info",
                    description=f"Artifact {attempt_dir.name} is older than {max_age_days} days",
                    remediation=f"Remove stale artifact: {attempt_dir}",
                    auto_fixable=True,
                ))
        except Exception:
            pass

    return issues


def check_snapshot_health() -> Issue | None:
    """Check snapshot storage health."""
    if not SNAPSHOT_ROOT.exists():
        return Issue(
            name="missing_snapshot_root",
            severity="warning",
            description=f"Snapshot root missing: {SNAPSHOT_ROOT}",
            remediation="Create snapshot root directory",
            auto_fixable=True,
        )

    # Check for snapshots inside zera profile (unsafe)
    internal_dir = HERMES_ZERA_PROFILE / "backups" / "_snapshots"
    if internal_dir.exists():
        count = len(list(internal_dir.iterdir()))
        if count > 0:
            return Issue(
                name="unsafe_snapshots",
                severity="critical",
                description=f"{count} snapshots stored inside zera profile (unsafe)",
                remediation="Move snapshots to external storage",
                auto_fixable=False,
            )

    return None


def remediate(issue: Issue, dry_run: bool = False) -> bool:
    """Attempt to fix an issue."""
    if not issue.auto_fixable:
        return False

    if dry_run:
        print(f"  [DRY RUN] Would fix: {issue.name} — {issue.remediation}")
        return True

    try:
        if issue.name == "orphan_process" or issue.name == "invalid_pid_file":
            if PID_FILE.exists():
                PID_FILE.unlink()
            issue.fixed = True
            print(f"  ✅ Fixed: {issue.name}")
            return True

        elif issue.name == "expired_promotion":
            pstate = read_json(PROMOTION_STATE_FILE)
            if pstate.get("promotion", {}).get("enabled"):
                pstate["promotion"]["enabled"] = False
                pstate["promotion"]["auto_disabled_at"] = dt.datetime.now(dt.timezone.utc).isoformat()
                pstate["promotion"]["auto_disabled_reason"] = "expired"
                write_json(PROMOTION_STATE_FILE, pstate)
            issue.fixed = True
            print(f"  ✅ Fixed: {issue.name}")
            return True

        elif issue.name == "stale_kill_switch":
            if KILL_SWITCH_FILE.exists():
                KILL_SWITCH_FILE.unlink()
            issue.fixed = True
            print(f"  ✅ Fixed: {issue.name}")
            return True

        elif issue.name.startswith("missing_directory_"):
            dir_name = issue.name.replace("missing_directory_", "")
            for d in [EVOLUTION_DIR, SNAPSHOT_ROOT, ARTIFACT_BASE]:
                if d.name == dir_name and not d.exists():
                    d.mkdir(parents=True, exist_ok=True)
                    issue.fixed = True
                    print(f"  ✅ Fixed: {issue.name}")
                    return True

        elif issue.name.startswith("stale_artifact_"):
            artifact_name = issue.name.replace("stale_artifact_", "")
            artifact_path = ARTIFACT_BASE / artifact_name
            if artifact_path.exists():
                import shutil
                shutil.rmtree(artifact_path)
                issue.fixed = True
                print(f"  ✅ Fixed: {issue.name}")
                return True

        elif issue.name == "missing_snapshot_root":
            SNAPSHOT_ROOT.mkdir(parents=True, exist_ok=True)
            issue.fixed = True
            print(f"  ✅ Fixed: {issue.name}")
            return True

    except Exception as e:
        print(f"  ❌ Failed to fix {issue.name}: {e}")
        return False

    return False


def run_remediation(dry_run: bool = False, auto: bool = False, min_severity: str = "info") -> int:
    """Run all remediation checks."""
    severity_order = {"info": 0, "warning": 1, "critical": 2}
    min_sev = severity_order.get(min_severity, 0)

    print(f"Self-Healing Remediation (dry_run={dry_run}, auto={auto})")
    print("=" * 60)

    issues: list[Issue] = []

    # Run all checks
    checks = [
        check_orphan_process,
        check_expired_promotion,
        check_stale_kill_switch,
        check_snapshot_health,
    ]

    for check in checks:
        result = check()
        if result:
            issues.append(result)

    # Multi-result checks
    issues.extend(check_missing_directories())
    issues.extend(check_stale_artifacts())

    # Filter by severity
    issues = [i for i in issues if severity_order.get(i.severity, 0) >= min_sev]

    if not issues:
        print("  ✅ No issues found")
        return 0

    # Sort by severity
    issues.sort(key=lambda x: -severity_order.get(x.severity, 0))

    print(f"\n  Found {len(issues)} issue(s):\n")
    for issue in issues:
        sev_icon = {"critical": "🔴", "warning": "🟡", "info": "🔵"}.get(issue.severity, " ")
        print(f"  {sev_icon} [{issue.severity}] {issue.name}")
        print(f"      {issue.description}")
        if issue.auto_fixable:
            print(f"      Auto-fixable: ✅ {issue.remediation}")
        else:
            print(f"      Manual action: {issue.remediation}")

    # Auto-remediate if requested
    if auto:
        print(f"\n  Remediating auto-fixable issues...")
        fixed = 0
        for issue in issues:
            if issue.auto_fixable:
                if remediate(issue, dry_run=dry_run):
                    fixed += 1
        print(f"\n  Fixed {fixed}/{len(issues)} issue(s)")
    else:
        auto_fixable = sum(1 for i in issues if i.auto_fixable)
        if auto_fixable > 0:
            print(f"\n  {auto_fixable} issue(s) can be auto-fixed with --auto")

    return 1 if any(i.severity == "critical" for i in issues) else 0


def main() -> int:
    parser = argparse.ArgumentParser(description="Self-Healing Remediation Engine")
    parser.add_argument("--dry-run", action="store_true", help="Show what would be fixed without making changes")
    parser.add_argument("--auto", action="store_true", help="Automatically fix auto-fixable issues")
    parser.add_argument("--min-severity", default="info", choices=["info", "warning", "critical"],
                        help="Minimum severity to report")
    args = parser.parse_args()

    return run_remediation(dry_run=args.dry_run, auto=args.auto, min_severity=args.min_severity)


if __name__ == "__main__":
    raise SystemExit(main())
