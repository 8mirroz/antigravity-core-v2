#!/usr/bin/env python3
"""
Validate the ruflo reference integration for Antigravity Core.

Checks:
- ruflo is registered in the external repo catalog
- agentic-ide build profile includes it as a reference-only integration
- a local clone is present and contains the guardrail scripts we intend to borrow
"""

from __future__ import annotations

import argparse
import os
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

DEFAULT_REPO_PATH = Path(os.environ.get("RUFLO_REPO_PATH", "/tmp/ruflo"))

EXPECTED_FILES = [
    "README.md",
    "AGENTS.md",
    "scripts/audit-env-var-precedence.mjs",
    "scripts/audit-exit-bypass-antipattern.mjs",
    "scripts/audit-fix-invariants.mjs",
    "scripts/smoke-workflows-yaml.mjs",
    "docs/QUALITY-SWEEP.md",
    "docs/STATUS.md",
]


def _read_text(path: Path) -> str:
    return path.read_text(encoding="utf-8")


def _extract_indented_block(text: str, marker: str) -> str:
    lines = text.splitlines()
    start = None
    for idx, line in enumerate(lines):
        if marker in line:
            start = idx
            break
    if start is None:
        return ""

    block = [lines[start]]
    for line in lines[start + 1 :]:
        if re.match(r"^\s*-\s+id:\s+", line):
            break
        block.append(line)
    return "\n".join(block)


def run_checks(repo_path: Path | None = None) -> dict:
    repo_path = repo_path or DEFAULT_REPO_PATH
    external_text = _read_text(ROOT / "configs" / "external_repos.yaml")
    builds_text = _read_text(ROOT / "configs" / "builds" / "agentic-ide.yaml")
    mcp_profiles = json.loads(_read_text(ROOT / "configs" / "tooling" / "mcp_profiles.json"))

    ruflo_block = _extract_indented_block(external_text, '- id: "ruflo"')
    reference_only_block = _extract_indented_block(builds_text, "reference_only:")
    reference_only = re.findall(r'^\s*-\s*"([^"]+)"\s*$', reference_only_block, flags=re.MULTILINE)
    ruflo_server = mcp_profiles.get("servers", {}).get("ruflo")
    swarm_profile = mcp_profiles.get("profiles", {}).get("swarm", {})
    swarm_servers = swarm_profile.get("servers", [])

    checks = {
        "registry_entry": {
            "ok": 'repo: "ruvnet/ruflo"' in ruflo_block,
            "details": ruflo_block,
        },
        "build_profile_reference": {
            "ok": "ruflo" in reference_only,
            "details": reference_only,
        },
        "local_clone": {
            "ok": repo_path.exists() and repo_path.is_dir(),
            "details": str(repo_path),
        },
        "core_files_present": {
            "ok": repo_path.exists() and all((repo_path / rel).exists() for rel in EXPECTED_FILES),
            "details": [rel for rel in EXPECTED_FILES if not (repo_path / rel).exists()],
        },
        "mcp_server_registered": {
            "ok": isinstance(ruflo_server, dict) and "ruflo@latest mcp start" in " ".join(ruflo_server.get("args", [])),
            "details": ruflo_server,
        },
        "swarm_profile_wired": {
            "ok": "ruflo" in swarm_servers,
            "details": swarm_servers,
        },
    }

    ok = all(item["ok"] for item in checks.values())
    return {"ok": ok, "repo_path": str(repo_path), "checks": checks}


def main() -> int:
    parser = argparse.ArgumentParser(description="Validate ruflo integration in Antigravity Core")
    parser.add_argument("--repo-path", type=Path, default=DEFAULT_REPO_PATH, help="path to the downloaded ruflo checkout")
    parser.add_argument("--json", action="store_true", help="emit machine-readable JSON")
    args = parser.parse_args()

    report = run_checks(args.repo_path)

    if args.json:
        print(json.dumps(report, ensure_ascii=False, indent=2))
    else:
        print(f"ruflo integration check for {report['repo_path']}")
        for name, item in report["checks"].items():
            status = "OK" if item["ok"] else "FAIL"
            print(f"- {name}: {status}")
            if not item["ok"]:
                print(f"  details: {item['details']}")

    return 0 if report["ok"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
