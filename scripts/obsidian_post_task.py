#!/usr/bin/env python3
"""Run a command and auto-sync Obsidian project memory on success."""

from __future__ import annotations

import argparse
import subprocess
import sys
from pathlib import Path


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Post-task Obsidian sync wrapper.")
    parser.add_argument("--project-root", default=".")
    parser.add_argument("--project-name")
    parser.add_argument("--project-stage", default="discovery")
    parser.add_argument("--project-status", default="in-progress")
    parser.add_argument("--agent-role", choices=["orchestrator", "engineer", "reviewer", "council"])
    parser.add_argument("--skip-sync", action="store_true")
    parser.add_argument("--dry-run", action="store_true")
    parser.add_argument("command", nargs=argparse.REMAINDER)
    return parser.parse_args()


def main() -> int:
    args = parse_args()
    if not args.command:
        raise SystemExit("Provide a command after --, for example: -- bash scripts/run_quality_checks.sh")

    command = args.command
    if command and command[0] == "--":
        command = command[1:]
    if not command:
        raise SystemExit("Empty command after stripping separator.")

    project_root = Path(args.project_root).resolve()
    project_name = args.project_name or project_root.name

    run_command = command
    sync_command = [
        sys.executable,
        str(Path(__file__).resolve().parent / "obsidian_auto_sync.py"),
        "--project-root",
        str(project_root),
        "--project-name",
        project_name,
        "--project-stage",
        args.project_stage,
        "--project-status",
        args.project_status,
    ]
    if args.agent_role:
        sync_command.extend(["--agent-role", args.agent_role])

    if args.dry_run:
        print("RUN:")
        print(" ".join(run_command))
        if not args.skip_sync:
            print("SYNC:")
            print(" ".join(sync_command))
        return 0

    completed = subprocess.run(run_command, cwd=str(project_root))
    if completed.returncode != 0:
        return completed.returncode

    if not args.skip_sync:
        subprocess.run(sync_command, check=True)

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
