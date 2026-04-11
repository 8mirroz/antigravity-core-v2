#!/usr/bin/env python3
from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path
from typing import Any

import yaml


ROOT = Path(__file__).resolve().parents[2]
REGISTRY_PATH = ROOT / "configs/rules/rules.registry.yaml"
RULES_DOC_PATH = ROOT / "RULES.md"
RULES_DIR = ROOT / "configs/rules"

REQUIRED_ENTRY_FIELDS = {
    "id",
    "title",
    "path",
    "role",
    "layer",
    "priority",
    "required",
    "consumer",
    "status",
    "source_of_truth",
    "last_verified",
    "supersedes",
    "dependencies",
    "loader_scope",
}


def _load_yaml(path: Path) -> dict[str, Any]:
    data = yaml.safe_load(path.read_text(encoding="utf-8"))
    if not isinstance(data, dict):
        raise ValueError(f"{path} must parse to a mapping")
    return data


def _extract_rules_doc_paths(text: str) -> list[str]:
    # Lines like: "1. `configs/rules/WORKSPACE_STANDARD.md`"
    pattern = re.compile(r"^\s*\d+\.\s+`([^`]+)`(?:\s+.*)?$")
    out: list[str] = []
    for line in text.splitlines():
        match = pattern.match(line)
        if match:
            out.append(match.group(1))
    return out


def validate() -> dict[str, Any]:
    issues: list[str] = []
    warnings: list[str] = []

    if not REGISTRY_PATH.exists():
        raise ValueError(f"Missing registry file: {REGISTRY_PATH}")
    if not RULES_DOC_PATH.exists():
        raise ValueError(f"Missing RULES.md: {RULES_DOC_PATH}")

    registry = _load_yaml(REGISTRY_PATH)
    entries = registry.get("entries", [])
    if not isinstance(entries, list):
        raise ValueError("rules.registry.yaml: entries must be a list")

    by_id: dict[str, dict[str, Any]] = {}
    active_entry_ids: list[str] = []

    for idx, row in enumerate(entries):
        if not isinstance(row, dict):
            issues.append(f"entries[{idx}] must be a mapping")
            continue
        missing = sorted(REQUIRED_ENTRY_FIELDS - set(row.keys()))
        if missing:
            issues.append(f"entry '{row.get('id', f'#{idx}')}' missing fields: {', '.join(missing)}")
            continue

        rid = str(row["id"])
        if rid in by_id:
            issues.append(f"duplicate entry id: {rid}")
        by_id[rid] = row

        rel_path = str(row["path"])
        if not (ROOT / rel_path).exists():
            issues.append(f"path does not exist for {rid}: {rel_path}")

        status = str(row.get("status", "")).lower()
        if status not in {"active", "experimental", "deprecated"}:
            issues.append(f"invalid status for {rid}: {status}")
        if status == "active":
            active_entry_ids.append(rid)

    human_order = registry.get("human_read_order", [])
    if not isinstance(human_order, list):
        issues.append("human_read_order must be a list")
        human_order = []

    for rid in human_order:
        if rid not in by_id:
            issues.append(f"human_read_order references unknown id: {rid}")
        elif str(by_id[rid].get("status", "")).lower() != "active":
            warnings.append(f"human_read_order includes non-active id: {rid}")

    rules_doc = RULES_DOC_PATH.read_text(encoding="utf-8")
    rules_doc_paths = _extract_rules_doc_paths(rules_doc)
    expected_paths = [str(by_id[rid]["path"]) for rid in human_order if rid in by_id]

    if rules_doc_paths != expected_paths:
        issues.append("RULES.md ordered list does not match registry human_read_order")

    # Ensure all rule markdown files are represented by active/experimental registry entries.
    listed_paths = {
        str(row.get("path"))
        for row in entries
        if isinstance(row, dict) and str(row.get("status", "")).lower() in {"active", "experimental", "deprecated"}
    }
    rule_files = sorted(str(p.relative_to(ROOT)) for p in RULES_DIR.glob("*.md"))
    missing_rule_files = [p for p in rule_files if p not in listed_paths]
    if missing_rule_files:
        issues.append(f"rules not represented in registry: {', '.join(missing_rule_files)}")

    status = "ok" if not issues else "error"
    return {
        "status": status,
        "issues": issues,
        "warnings": warnings,
        "counts": {
            "entries_total": len(entries),
            "entries_active": len(active_entry_ids),
            "rules_files": len(rule_files),
            "rules_doc_paths": len(rules_doc_paths),
        },
    }


def main() -> int:
    parser = argparse.ArgumentParser(description="Validate canonical rules registry and RULES.md parity")
    parser.add_argument("--json", action="store_true", help="Output JSON only")
    args = parser.parse_args()

    report = validate()
    if args.json:
        print(json.dumps(report, ensure_ascii=False, indent=2))
    else:
        print(f"status={report['status']}")
        print(f"issues={len(report['issues'])} warnings={len(report['warnings'])}")
        for issue in report["issues"]:
            print(f"- ERROR: {issue}")
        for warn in report["warnings"]:
            print(f"- WARN: {warn}")
    return 0 if report["status"] == "ok" else 1


if __name__ == "__main__":
    raise SystemExit(main())
