#!/usr/bin/env python3
"""Auto-discover project artifacts and sync them into Obsidian project memory."""

from __future__ import annotations

import argparse
import subprocess
import sys
from pathlib import Path

PLAN_PATTERNS = [
    "*plan*.md",
    "*roadmap*.md",
    "*backlog*.md",
]
REPORT_PATTERNS = [
    "*report*.md",
    "*summary*.md",
    "*retro*.md",
]
SEARCH_DIRS = ["docs", "audit", "explore", "."]


def newest_match(root: Path, patterns: list[str]) -> Path | None:
    matches: list[Path] = []
    for search_dir in SEARCH_DIRS:
        base = root / search_dir
        if not base.exists():
            continue
        for pattern in patterns:
            matches.extend(path for path in base.rglob(pattern) if path.is_file())
    if not matches:
        return None
    return max(matches, key=lambda path: path.stat().st_mtime)


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Auto-sync latest project artifacts into Obsidian memory.")
    parser.add_argument("--project-root", default=".")
    parser.add_argument("--project-name")
    parser.add_argument("--project-stage", default="discovery")
    parser.add_argument("--project-status", default="in-progress")
    parser.add_argument("--plan-file")
    parser.add_argument("--report-file")
    parser.add_argument("--research-note")
    parser.add_argument("--decision-note")
    parser.add_argument("--handoff-note")
    parser.add_argument("--agent-role", choices=["orchestrator", "engineer", "reviewer", "council"])
    parser.add_argument("--dry-run", action="store_true")
    return parser.parse_args()


def main() -> int:
    args = parse_args()
    project_root = Path(args.project_root).resolve()
    project_name = args.project_name or project_root.name

    global SEARCH_DIRS
    SEARCH_DIRS = [name for name in ["docs", "audit", "explore"] if (project_root / name).exists()]
    if not SEARCH_DIRS:
        SEARCH_DIRS = ["."]

    plan_file = Path(args.plan_file).resolve() if args.plan_file else newest_match(project_root, PLAN_PATTERNS)
    report_file = Path(args.report_file).resolve() if args.report_file else newest_match(project_root, REPORT_PATTERNS)

    command = [
        sys.executable,
        str((Path(__file__).resolve().parent / "obsidian_project.py")),
        "sync",
        "--project-name",
        project_name,
        "--project-root",
        str(project_root),
        "--stage",
        args.project_stage,
        "--status",
        args.project_status,
        "--json",
    ]

    if plan_file:
        command.extend(["--plan-file", str(plan_file)])
    if report_file:
        command.extend(["--report-file", str(report_file)])
    if args.research_note:
        command.extend(["--research-note", args.research_note])
    if args.decision_note:
        command.extend(["--decision-note", args.decision_note])
    if args.handoff_note:
        command.extend(["--handoff-note", args.handoff_note])
    if args.agent_role:
        command.extend(["--agent-role", args.agent_role])

    if args.dry_run:
        print("COMMAND:")
        print(" ".join(command))
        print(f"PLAN_FILE={plan_file or ''}")
        print(f"REPORT_FILE={report_file or ''}")
        return 0

    completed = subprocess.run(command, check=True, capture_output=True, text=True)
    print(completed.stdout.strip())
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
