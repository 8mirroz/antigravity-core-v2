#!/usr/bin/env python3
"""
Workflow Integrity Doctor

Checks:
1. All workflow references in .agent/config/workflow_sets.active.json exist on disk
2. All workflow references in configs/tooling/workflow_sets_catalog.json exist on disk
3. No dangling references in .agent/workflows/ catalog

Exit codes:
  0 — All workflows integrity checks pass
  1 — One or more workflow files missing
"""
from __future__ import annotations

import json
import sys
from pathlib import Path
from typing import Any

GREEN = "\033[0;32m"
RED = "\033[0;31m"
YELLOW = "\033[1;33m"
NC = "\033[0m"


def _load_json(path: Path) -> Any:
    if not path.exists():
        return None
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except Exception:
        return None


def _collect_workflow_refs(data: Any, refs: list[str], prefix: str = "") -> None:
    """Recursively collect workflow file references from JSON structure."""
    if isinstance(data, dict):
        for key, value in data.items():
            if key.endswith("_workflow") or key.endswith("_workflow_path") or key == "workflow":
                if isinstance(value, str) and value.strip():
                    refs.append(value.strip())
            else:
                _collect_workflow_refs(value, refs, prefix=key)
    elif isinstance(data, list):
        for item in data:
            _collect_workflow_refs(item, refs)


def _resolve_workflow_path(repo_root: Path, ref: str) -> Path:
    """Resolve a workflow reference to an absolute path."""
    # Common patterns
    if ref.startswith(".agent/workflows/"):
        return repo_root / ref
    if ref.startswith("workflows/"):
        return repo_root / ref
    if ref.startswith(".agent/workflows/") or ref.endswith(".md"):
        return repo_root / ref
    # Default: try .agent/workflows/
    return repo_root / ".agent" / "workflows" / ref


def _read_text(path: Path) -> str | None:
    try:
        return path.read_text(encoding="utf-8")
    except Exception:
        return None


def check_workflow_integrity(repo_root: Path) -> dict[str, Any]:
    results: dict[str, Any] = {
        "ok": True,
        "checked_sources": [],
        "missing_workflows": [],
        "found_workflows": [],
        "projection_files": [],
        "warnings": [],
    }

    # Check active workflow sets
    active_path = repo_root / ".agent" / "config" / "workflow_sets.active.json"
    active_data = _load_json(active_path)
    if active_data is not None:
        results["checked_sources"].append(str(active_path))
        refs: list[str] = []
        _collect_workflow_refs(active_data, refs)
        for ref in refs:
            resolved = _resolve_workflow_path(repo_root, ref)
            if resolved.exists():
                results["found_workflows"].append(ref)
            else:
                results["missing_workflows"].append({
                    "reference": ref,
                    "resolved_path": str(resolved),
                    "source": str(active_path),
                })
                results["ok"] = False

    # Check workflow sets catalog
    catalog_path = repo_root / "configs" / "tooling" / "workflow_sets_catalog.json"
    catalog_data = _load_json(catalog_path)
    if catalog_data is not None:
        results["checked_sources"].append(str(catalog_path))
        refs = []
        _collect_workflow_refs(catalog_data, refs)
        for ref in refs:
            resolved = _resolve_workflow_path(repo_root, ref)
            if resolved.exists():
                results["found_workflows"].append(ref)
            else:
                # Avoid duplicates
                already = any(m["reference"] == ref for m in results["missing_workflows"])
                if not already:
                    results["missing_workflows"].append({
                        "reference": ref,
                        "resolved_path": str(resolved),
                        "source": str(catalog_path),
                    })
                    results["ok"] = False

    # Check actual workflows directory
    wf_dir = repo_root / ".agent" / "workflows"
    if wf_dir.exists():
        actual_files = sorted(str(f.relative_to(repo_root)) for f in wf_dir.rglob("*.md") if f.is_file())
        results["actual_workflow_files"] = actual_files
    else:
        results["warnings"].append(".agent/workflows/ directory does not exist")

    projection_dir = repo_root / ".agents" / "workflows"
    if projection_dir.exists():
        projection_files = sorted(str(f.relative_to(repo_root)) for f in projection_dir.rglob("*.md") if f.is_file())
        results["projection_files"] = projection_files
    else:
        results["warnings"].append(".agents/workflows/ directory does not exist")

    # Stability guardrail: if both source and projection are present, their shared
    # genesis workflow must stay byte-identical.
    source_genesis = wf_dir / "genesis.md"
    projection_genesis = projection_dir / "genesis.md"
    if source_genesis.exists() and projection_genesis.exists():
        source_text = _read_text(source_genesis)
        projection_text = _read_text(projection_genesis)
        if source_text is None or projection_text is None:
            results["warnings"].append("Unable to read genesis.md from source or projection directory")
        elif source_text != projection_text:
            results["ok"] = False
            results["missing_workflows"].append({
                "reference": ".agents/workflows/genesis.md",
                "resolved_path": str(projection_genesis),
                "source": str(source_genesis),
                "reason": "projection_content_drift",
            })

    return results


def main() -> int:
    repo_root = Path(__file__).resolve().parents[2]
    print(f"{YELLOW}{'='*60}{NC}")
    print(f"{YELLOW}Workflow Integrity Check{NC}")
    print(f"{YELLOW}{'='*60}{NC}\n")

    results = check_workflow_integrity(repo_root)

    print(f"Checked sources: {len(results['checked_sources'])}")
    for src in results["checked_sources"]:
        print(f"  ✅ {src}")

    print(f"\nFound workflows: {len(set(results['found_workflows']))}")
    for wf in sorted(set(results["found_workflows"])):
        print(f"  ✅ {wf}")

    if results["missing_workflows"]:
        print(f"\n{RED}❌ Missing workflows: {len(results['missing_workflows'])}{NC}")
        for item in results["missing_workflows"]:
            print(f"  {RED}• {item['reference']} (expected at: {item['resolved_path']}){NC}")

    if results["warnings"]:
        print(f"\n{YELLOW}⚠️  Warnings: {len(results['warnings'])}{NC}")
        for w in results["warnings"]:
            print(f"  {YELLOW}• {w}{NC}")

    if results.get("actual_workflow_files"):
        print(f"\nActual workflow files on disk: {len(results['actual_workflow_files'])}")
        for f in results["actual_workflow_files"]:
            print(f"  📄 {f}")

    print(f"\n{'='*60}")
    if results["ok"]:
        print(f"{GREEN}✅ Workflow integrity check passed{NC}")
    else:
        print(f"{RED}❌ Workflow integrity check FAILED — {len(results['missing_workflows'])} missing workflow(s){NC}")
    print(f"{'='*60}")

    # CRITICAL: Exit non-zero if any workflows missing (audit finding: workflow drift)
    if not results["ok"]:
        sys.exit(1)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
