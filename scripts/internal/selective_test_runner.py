#!/usr/bin/env python3
from __future__ import annotations

import argparse
import json
import subprocess
import sys
from pathlib import Path
from typing import Any

import yaml

REPO_ROOT = Path(__file__).resolve().parents[2]
ENGINE_PATH = REPO_ROOT / "configs/tooling/selective_test_engine.yaml"


def _symbolic_commands(python_cmd: str, pytest_cmd: str) -> dict[str, list[str]]:
    return {
        "secrets_scan": [
            f"{python_cmd} - <<'PY'\n"
        "import json\n"
        "from pathlib import Path\n"
        "p=Path('/Users/user/.gemini/antigravity/mcp_config.json')\n"
        "data=json.loads(p.read_text(encoding='utf-8'))\n"
        "violations=[]\n"
        "for name,cfg in (data.get('mcpServers') or {}).items():\n"
        "    if isinstance(cfg,dict):\n"
        "        env=cfg.get('env')\n"
        "        if isinstance(env,dict):\n"
        "            for k,v in env.items():\n"
        "                ku=str(k).upper()\n"
        "                if any(t in ku for t in ('KEY','TOKEN','SECRET','PASSWORD')) and isinstance(v,str):\n"
        "                    s=v.strip()\n"
        "                    if s and not s.startswith('${'):\n"
        "                        violations.append(f'env:{name}:{k}')\n"
        "        args=cfg.get('args')\n"
        "        if isinstance(args,list):\n"
        "            for i,a in enumerate(args):\n"
        "                s=str(a)\n"
        "                if ('X-API-KEY:' in s or 'X-Goog-Api-Key:' in s) and '${' not in s:\n"
        "                    violations.append(f'arg:{name}:{i}')\n"
        "print(f'inline_env_secret_violations={len(violations)}')\n"
        "if violations:\n"
        "    print('\\n'.join(violations))\n"
        "    raise SystemExit(1)\n"
        "PY"
        ],
        "config_schema_check": [f"{python_cmd} scripts/internal/validate_global_configs.py"],
        "import_smoke": [f"{pytest_cmd} repos/packages/agent-os/tests/test_modular_loading.py"],
        "full_regression": ["make test-regression"],
        "deep_review": ["make test-governance"],
        "benchmark_suite": ["make test-benchmark"],
    }


def _load_yaml(path: Path) -> dict[str, Any]:
    payload = yaml.safe_load(path.read_text(encoding="utf-8"))
    if not isinstance(payload, dict):
        raise ValueError(f"Invalid YAML root at {path}")
    return payload


def _path_to_command(path_str: str, python_cmd: str, pytest_cmd: str) -> str:
    path = Path(path_str)
    normalized = path.as_posix()
    if "/tests/" in f"/{normalized}" or normalized.startswith("tests/"):
        return f"{pytest_cmd} {path_str}"
    if path.suffix != ".py":
        return f"{pytest_cmd} {path_str}"
    if path_str.endswith("mcp_profile_consistency_checker.py"):
        return f"{python_cmd} {path_str} --json"
    return f"{python_cmd} {path_str}"


def build_execution_plan(
    engine: dict[str, Any],
    diff_types: list[str],
    risk_score: int,
    python_cmd: str,
    pytest_cmd: str,
) -> dict[str, Any]:
    symbolic = _symbolic_commands(python_cmd, pytest_cmd)
    selected_checks: list[str] = []
    commands: list[str] = []
    unresolved_checks: list[str] = []
    unresolved_diff_types: list[str] = []

    for check in engine.get("cheap_always", []) or []:
        selected_checks.append(str(check))
        cmd_list = symbolic.get(str(check))
        if cmd_list:
            commands.extend(cmd_list)
        else:
            unresolved_checks.append(str(check))

    targeted = engine.get("targeted_by_diff", {}) or {}
    for diff in diff_types:
        rows = targeted.get(diff)
        if rows is None:
            unresolved_diff_types.append(diff)
            continue
        selected_checks.append(f"diff:{diff}")
        for row in rows:
            commands.append(_path_to_command(str(row), python_cmd, pytest_cmd))

    expensive = engine.get("expensive_on_high_risk", {}) or {}
    threshold = int(expensive.get("risk_score_min", 10**9))
    if risk_score >= threshold:
        for check in expensive.get("run", []) or []:
            selected_checks.append(str(check))
            cmd_list = symbolic.get(str(check))
            if cmd_list:
                commands.extend(cmd_list)
            else:
                unresolved_checks.append(str(check))

    deduped: list[str] = []
    seen = set()
    for cmd in commands:
        if cmd in seen:
            continue
        seen.add(cmd)
        deduped.append(cmd)

    return {
        "engine_path": str(ENGINE_PATH.relative_to(REPO_ROOT)),
        "diff_types": diff_types,
        "risk_score": risk_score,
        "selected_checks": selected_checks,
        "commands": deduped,
        "unresolved_checks": sorted(set(unresolved_checks)),
        "unresolved_diff_types": sorted(set(unresolved_diff_types)),
    }


def run_commands(commands: list[str]) -> list[dict[str, Any]]:
    results: list[dict[str, Any]] = []
    for cmd in commands:
        proc = subprocess.run(cmd, cwd=str(REPO_ROOT), shell=True, text=True, capture_output=True)
        results.append(
            {
                "command": cmd,
                "exit_code": proc.returncode,
                "stdout_tail": proc.stdout[-2000:],
                "stderr_tail": proc.stderr[-2000:],
            }
        )
        if proc.returncode != 0:
            break
    return results


def main() -> int:
    parser = argparse.ArgumentParser(description="Deterministic test/check planner from selective_test_engine.yaml")
    parser.add_argument("--diff-type", action="append", default=[], help="Diff class key from targeted_by_diff")
    parser.add_argument("--risk-score", type=int, default=0, help="Risk score used for expensive_on_high_risk")
    parser.add_argument("--python-cmd", default="python3", help="Python command prefix used for generated commands")
    parser.add_argument("--pytest-cmd", default="pytest -q", help="Pytest command prefix used for generated commands")
    parser.add_argument("--execute", action="store_true", help="Execute selected commands sequentially")
    parser.add_argument("--json", action="store_true", help="Output JSON")
    args = parser.parse_args()

    engine = _load_yaml(ENGINE_PATH)
    plan = build_execution_plan(
        engine,
        [str(x) for x in args.diff_type],
        int(args.risk_score),
        str(args.python_cmd),
        str(args.pytest_cmd),
    )

    payload: dict[str, Any] = {"status": "ok", "plan": plan}
    if plan["unresolved_checks"] or plan["unresolved_diff_types"]:
        payload["status"] = "warn"

    if args.execute:
        run_results = run_commands(plan["commands"])
        payload["run_results"] = run_results
        if any(r.get("exit_code") != 0 for r in run_results):
            payload["status"] = "error"

    if args.json:
        print(json.dumps(payload, ensure_ascii=False, indent=2))
    else:
        print(f"status={payload['status']}")
        print(f"engine={plan['engine_path']}")
        print(f"diff_types={','.join(plan['diff_types']) if plan['diff_types'] else '-'}")
        print(f"risk_score={plan['risk_score']}")
        print("commands:")
        for cmd in plan["commands"]:
            print(f"- {cmd}")
        if plan["unresolved_checks"]:
            print(f"unresolved_checks={','.join(plan['unresolved_checks'])}")
        if plan["unresolved_diff_types"]:
            print(f"unresolved_diff_types={','.join(plan['unresolved_diff_types'])}")

    if payload["status"] == "error":
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
