"""CLI implementation for patternctl Operator Interface."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path
from typing import Any

from agent_os.pattern_intelligence.contracts import (
    LifecycleState,
    TaskPatternContext,
)
from agent_os.pattern_intelligence.doctor import PatternDoctor
from agent_os.pattern_intelligence.evaluator import ShadowEvaluator
from agent_os.pattern_intelligence.lock import PatternLockManager
from agent_os.pattern_intelligence.prompts_chat_adapter import PromptsChatAdapter
from agent_os.pattern_intelligence.registry import PatternRegistry
from agent_os.pattern_intelligence.retriever import PatternRetriever
from agent_os.pattern_intelligence.validator import StaticValidator


def main(args_list: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        prog="patternctl",
        description="Pattern Intelligence System Operator Interface for Agent OS",
    )
    parser.add_argument("--json", action="store_true", help="Format output as JSON")
    subparsers = parser.add_subparsers(dest="command", help="Available commands")

    # doctor
    subparsers.add_parser("doctor", help="Run diagnostic health checks on registry and locks")

    # search
    search_p = subparsers.add_parser("search", help="Search for patterns in registry")
    search_p.add_argument("--query", "-q", default="", help="Query string")
    search_p.add_argument("--state", default=None, help="Filter by state (approved, shadow, candidate, etc)")

    # resolve
    resolve_p = subparsers.add_parser("resolve", help="Resolve activation bundle for a task context")
    resolve_p.add_argument("--intent", required=True, help="Task intent description")
    resolve_p.add_argument("--role", default="engineer", help="Agent role")
    resolve_p.add_argument("--complexity", default="C2", help="Task complexity C1..C5")
    resolve_p.add_argument("--stack", default="general", help="Comma-separated stack technologies")

    # validate
    subparsers.add_parser("validate", help="Validate registry manifests and sources")

    # eval
    eval_p = subparsers.add_parser("eval", help="Run shadow evaluation on a pattern")
    eval_p.add_argument("--id", required=True, help="Pattern ID to evaluate")

    # promote / deprecate / revoke
    prom_p = subparsers.add_parser("promote", help="Promote pattern from shadow -> approved")
    prom_p.add_argument("--id", required=True, help="Pattern ID")
    prom_p.add_argument("--force", action="store_true", help="Force promotion bypassing human approval check")

    dep_p = subparsers.add_parser("deprecate", help="Mark pattern as deprecated")
    dep_p.add_argument("--id", required=True, help="Pattern ID")

    rev_p = subparsers.add_parser("revoke", help="Immediately revoke pattern")
    rev_p.add_argument("--id", required=True, help="Pattern ID")
    rev_p.add_argument("--reason", default="security_violation", help="Revocation reason")

    # lock / update / rollback
    lock_p = subparsers.add_parser("lock", help="Build baseline .agent/patterns.lock.yaml")
    lock_p.add_argument("--project-type", default="general", help="Project type")

    # import-oss
    imp_p = subparsers.add_parser("import-oss", help="Import pinned prompts.chat CSV dataset")
    imp_p.add_argument("--file", required=True, help="CSV snapshot file path")

    args = parser.parse_args(args_list)

    if not args.command:
        parser.print_help()
        return 0

    registry = PatternRegistry()
    registry.load_from_disk()
    lock_manager = PatternLockManager()
    evaluator = ShadowEvaluator(registry)
    retriever = PatternRetriever(registry)

    result_data: dict[str, Any] = {"status": "ok"}

    try:
        if args.command == "doctor":
            result_data = PatternDoctor.diagnose(registry, lock_manager)

        elif args.command == "search":
            state_filter = args.state
            manifests = registry.list_patterns(state=state_filter)
            q = args.query.lower()
            if q:
                manifests = [m for m in manifests if q in m.name.lower() or q in m.summary.lower()]
            result_data = {
                "count": len(manifests),
                "results": [m.to_dict() for m in manifests],
            }

        elif args.command == "resolve":
            stacks = [s.strip() for s in args.stack.split(",") if s.strip()]
            lock = lock_manager.load_lock()
            context = TaskPatternContext(
                intent=args.intent,
                role=args.role,
                complexity=args.complexity,
                stack=stacks,
                project_lock=lock,
                available_capabilities=["exec_command", "filesystem", "network"],
            )
            bundle = retriever.resolve(context)
            result_data = bundle.to_dict()

        elif args.command == "validate":
            patterns = registry.list_patterns()
            known_ids = {p.id for p in patterns}
            issues = []
            for p in patterns:
                ok, errs = StaticValidator.validate(p, known_manifest_ids=known_ids)
                if not ok:
                    issues.append({"pattern_id": p.id, "errors": errs})
            result_data = {
                "valid": len(issues) == 0,
                "validated_count": len(patterns),
                "issues": issues,
            }

        elif args.command == "eval":
            result_data = evaluator.evaluate_shadow_candidate(args.id)

        elif args.command == "promote":
            ok, msg = evaluator.promote(args.id, force_human_override=args.force)
            result_data = {"success": ok, "message": msg}

        elif args.command == "deprecate":
            ok, msg = evaluator.deprecate(args.id)
            result_data = {"success": ok, "message": msg}

        elif args.command == "revoke":
            ok, msg = evaluator.revoke(args.id, reason=args.reason)
            result_data = {"success": ok, "message": msg}

        elif args.command == "lock":
            lock = lock_manager.create_baseline_lock(registry, project_type=args.project_type)
            result_data = {"success": True, "lock": lock.to_dict()}

        elif args.command == "import-oss":
            adapter = PromptsChatAdapter(registry)
            stats = adapter.import_from_csv(args.file)
            result_data = {"success": True, "import_stats": stats}

    except Exception as e:
        result_data = {"status": "error", "error": str(e)}

    if args.json:
        print(json.dumps(result_data, indent=2, ensure_ascii=False))
    else:
        _print_human(args.command, result_data)

    return 0 if result_data.get("status") != "error" else 1


def _print_human(command: str, data: dict[str, Any]) -> None:
    print(f"=== patternctl {command} ===")
    if "status" in data and data["status"] != "ok":
        print(f"Status: {data['status']}")
        if "error" in data:
            print(f"Error: {data['error']}")

    if command == "doctor":
        print(f"Overall Status: {data.get('status', 'unknown')}")
        print(f"Registry Count: {data.get('registry_patterns_count', 0)}")
        print(f"Lock Status:    {data.get('lock_status', 'none')}")
        if data.get("issues"):
            print("\nIssues:")
            for issue in data["issues"]:
                print(f"  ❌ {issue}")
        if data.get("warnings"):
            print("\nWarnings:")
            for w in data["warnings"]:
                print(f"  ⚠️ {w}")

    elif command == "resolve":
        print(f"Selection ID: {data.get('selection_id')}")
        print(f"Status:       {data.get('pattern_status')}")
        prim = data.get("primary")
        if prim:
            print(f"Primary:      {prim.get('name')} [{prim.get('id')}]")
        else:
            print("Primary:      None (no match)")

    elif command == "search":
        print(f"Found {data.get('count', 0)} patterns:")
        for r in data.get("results", []):
            print(f"  • {r.get('id')} ({r.get('state')}): {r.get('name')}")

    else:
        print(json.dumps(data, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    sys.exit(main())
