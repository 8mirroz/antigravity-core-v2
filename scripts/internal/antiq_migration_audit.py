#!/usr/bin/env python3
from __future__ import annotations

import argparse
import json
import subprocess
from pathlib import Path

OLD_PREFIX = "docs/AntiQ v3/"
NEW_PREFIX = "docs/antiq-v3/"


def run(cmd: list[str], cwd: Path) -> str:
    return subprocess.check_output(cmd, cwd=str(cwd), text=True)


def normalize_old_to_new(path: str) -> str:
    if path.startswith(OLD_PREFIX):
        return NEW_PREFIX + path[len(OLD_PREFIX):]
    return path


def main() -> int:
    parser = argparse.ArgumentParser(description="Audit AntiQ migration ambiguity (delete + untracked replacements).")
    parser.add_argument("--repo", default=".", help="Repo root to inspect")
    parser.add_argument("--json-out", default="", help="Optional path to write json report")
    parser.add_argument(
        "--allow-ambiguity",
        action="store_true",
        help="Do not fail exit code when rename ambiguity is detected",
    )
    args = parser.parse_args()

    repo = Path(args.repo).resolve()
    status = run(["git", "status", "--short", "--untracked-files=all"], repo).splitlines()

    deleted: set[str] = set()
    untracked: set[str] = set()

    for line in status:
        if not line:
            continue
        code = line[:2]
        path = line[3:].strip()
        if code == " D" and path.startswith(OLD_PREFIX):
            deleted.add(path)
        elif code == "??" and path.startswith(NEW_PREFIX):
            untracked.add(path)

    mapped = {d: normalize_old_to_new(d) for d in deleted}
    matched = {d: n for d, n in mapped.items() if n in untracked}
    unmatched_deleted = sorted(set(deleted) - set(matched.keys()))
    unmatched_untracked = sorted(set(untracked) - set(matched.values()))

    ambiguity_detected = bool(matched)
    report = {
        "repo": str(repo),
        "deleted_old_count": len(deleted),
        "untracked_new_count": len(untracked),
        "matched_rename_candidates": len(matched),
        "unmatched_deleted_count": len(unmatched_deleted),
        "unmatched_untracked_count": len(unmatched_untracked),
        "status": "rename_ambiguity_detected" if ambiguity_detected else "no_ambiguity_detected",
        "pass": not ambiguity_detected,
        "fail_criterion": "matched_rename_candidates > 0",
        "matched_examples": [{"old": o, "new": n} for o, n in list(sorted(matched.items()))[:10]],
        "unmatched_deleted_examples": unmatched_deleted[:10],
        "unmatched_untracked_examples": unmatched_untracked[:10],
    }

    if args.json_out:
        out = Path(args.json_out)
        out.parent.mkdir(parents=True, exist_ok=True)
        out.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    print(json.dumps(report, ensure_ascii=False, indent=2))
    if ambiguity_detected and not args.allow_ambiguity:
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
