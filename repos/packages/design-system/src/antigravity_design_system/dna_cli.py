"""CLI entrypoint for agds-dna command."""

import argparse
import json
import os
import sys
from typing import Any, List

from .dna.engine import (
    DecisionConflictError,
    DNAEngineError,
    approve_decision,
    audit_drift,
    build_effective,
    import_legacy_profile,
    init_profile,
    propose_decision,
    record_feedback,
    reject_decision,
)


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="agds-dna",
        description="Antigravity Design System - Two-layer Client Design DNA CLI",
    )
    subparsers = parser.add_subparsers(dest="command", help="Available subcommands")

    # init
    init_p = subparsers.add_parser("init", help="Initialize .design/ profile in target project path")
    init_p.add_argument("--path", default=".", help="Target project root directory (default: current directory)")
    init_p.add_argument("--from-baseline", help="Path to JSON file containing baseline DNA import")
    init_p.add_argument("--from-legacy", help="Path to legacy visual_dna_memory.json file")
    init_p.add_argument("--entry-key", help="Entry key inside legacy profile file")

    # record-feedback
    fb_p = subparsers.add_parser("record-feedback", help="Record a client feedback event into feedback-events.jsonl")
    fb_p.add_argument("--path", default=".", help="Target project root directory")
    fb_p.add_argument("--author", required=True, help="Author of the feedback (client/team member name)")
    fb_p.add_argument("--scope", default="general", help="Scope or component domain of feedback")
    fb_p.add_argument("--feedback", required=True, help="Feedback text/description")
    fb_p.add_argument("--evidence", help="Link or description of evidence (e.g. screenshot, document)")

    # propose
    prop_p = subparsers.add_parser("propose", help="Propose a design decision with an explicit verifiable patch")
    prop_p.add_argument("--path", default=".", help="Target project root directory")
    prop_p.add_argument("--author", required=True, help="Author/proposer of the decision")
    prop_p.add_argument("--scope", default="tokens", help="Scope of the decision")
    prop_p.add_argument("--patch", required=True, help="JSON string or path to JSON file containing structured patch")
    prop_p.add_argument("--feedback-id", help="Optional associated feedback event ID")
    prop_p.add_argument("--supersedes", help="Comma-separated list of superseded decision IDs")
    prop_p.add_argument("--reason", help="Rationale for proposal")

    # approve
    app_p = subparsers.add_parser("approve", help="Approve a proposed decision record")
    app_p.add_argument("--path", default=".", help="Target project root directory")
    app_p.add_argument("--decision-id", required=True, help="Proposal decision ID to approve")
    app_p.add_argument("--approver", required=True, help="Name of approver (Design Lead or Client)")
    app_p.add_argument("--supersedes", help="Comma-separated decision IDs explicitly superseded to resolve conflict")

    # reject
    rej_p = subparsers.add_parser("reject", help="Reject a proposed decision record")
    rej_p.add_argument("--path", default=".", help="Target project root directory")
    rej_p.add_argument("--decision-id", required=True, help="Proposal decision ID to reject")
    rej_p.add_argument("--author", required=True, help="Reviewer rejecting the proposal")
    rej_p.add_argument("--reason", help="Reason for rejection")

    # build-effective
    build_p = subparsers.add_parser("build-effective", help="Build effective-design-dna.json from baseline + approved decisions")
    build_p.add_argument("--path", default=".", help="Target project root directory")

    # audit
    audit_p = subparsers.add_parser("audit", help="Audit drift between effective DNA, decisions, and code implementation")
    audit_p.add_argument("--path", default=".", help="Target project root directory")
    audit_p.add_argument("--strict", action="store_true", help="Enable strict mode (non-zero exit code on any findings)")
    audit_p.add_argument("--json", action="store_true", help="Output audit report in raw JSON format")

    # import-legacy
    imp_p = subparsers.add_parser("import-legacy", help="Explicit one-time import of legacy profile into .design/ baseline")
    imp_p.add_argument("--path", default=".", help="Target project root directory")
    imp_p.add_argument("--legacy-path", required=True, help="Path to legacy registry file")
    imp_p.add_argument("--entry-key", help="Entry key inside legacy registry file")

    return parser


def parse_patch_argument(raw_patch: str) -> Any:
    """Parses a patch argument supplied either as a raw JSON string or a file path."""
    raw_patch = raw_patch.strip()
    if os.path.exists(raw_patch):
        with open(raw_patch, "r", encoding="utf-8") as f:
            return json.load(f)
    try:
        return json.loads(raw_patch)
    except json.JSONDecodeError as e:
        raise ValueError(f"Failed to parse patch JSON: {e}")


def parse_csv_list(raw_str: str) -> List[str]:
    """Parses a comma-separated string into a list of cleaned strings."""
    if not raw_str:
        return []
    return [s.strip() for s in raw_str.split(",") if s.strip()]


def main(args: list = None) -> None:
    parser = build_parser()
    parsed_args = parser.parse_args(args)

    if not parsed_args.command:
        parser.print_help()
        sys.exit(1)

    target_path = os.path.abspath(parsed_args.path)

    try:
        if parsed_args.command == "init":
            baseline_source = None
            if parsed_args.from_baseline:
                with open(parsed_args.from_baseline, "r", encoding="utf-8") as f:
                    baseline_source = json.load(f)

            legacy_source = None
            if parsed_args.from_legacy:
                with open(parsed_args.from_legacy, "r", encoding="utf-8") as f:
                    legacy_source = json.load(f)

            baseline, effective, mapping = init_profile(
                base_dir=target_path,
                baseline_source=baseline_source,
                legacy_source=legacy_source,
                entry_key=parsed_args.entry_key,
            )
            print(f"✓ Initialized Design DNA profile in '{target_path}/.design/'")
            print(f"  Baseline SHA-256: {baseline.sha256}")
            print(f"  Effective Profile: Built with {len(effective.approved_decisions)} approved decisions")
            sys.exit(0)

        elif parsed_args.command == "record-feedback":
            event = record_feedback(
                base_dir=target_path,
                author=parsed_args.author,
                scope=parsed_args.scope,
                feedback=parsed_args.feedback,
                evidence=parsed_args.evidence,
            )
            print(f"✓ Recorded feedback event '{event.id}' by {event.author} (scope: {event.scope})")
            sys.exit(0)

        elif parsed_args.command == "propose":
            patch = parse_patch_argument(parsed_args.patch)
            supersedes = parse_csv_list(parsed_args.supersedes)
            record = propose_decision(
                base_dir=target_path,
                author=parsed_args.author,
                scope=parsed_args.scope,
                patch=patch,
                feedback_id=parsed_args.feedback_id,
                supersedes=supersedes,
                reason=parsed_args.reason,
            )
            print(f"✓ Proposed decision '{record.id}' by {record.author} (scope: {record.scope})")
            sys.exit(0)

        elif parsed_args.command == "approve":
            supersedes = parse_csv_list(parsed_args.supersedes)
            record = approve_decision(
                base_dir=target_path,
                decision_id=parsed_args.decision_id,
                approver=parsed_args.approver,
                supersedes=supersedes,
            )
            print(f"✓ Approved decision '{record.id}' by {record.approver}. Effective profile updated.")
            sys.exit(0)

        elif parsed_args.command == "reject":
            record = reject_decision(
                base_dir=target_path,
                decision_id=parsed_args.decision_id,
                author=parsed_args.author,
                reason=parsed_args.reason,
            )
            print(f"✓ Rejected decision '{record.id}' by {record.approver}.")
            sys.exit(0)

        elif parsed_args.command == "build-effective":
            effective = build_effective(base_dir=target_path)
            print(f"✓ Built effective profile in '{target_path}/.design/effective-design-dna.json'")
            print(f"  Active approved decisions: {len(effective.approved_decisions)}")
            sys.exit(0)

        elif parsed_args.command == "import-legacy":
            baseline = import_legacy_profile(
                base_dir=target_path,
                legacy_path=parsed_args.legacy_path,
                entry_key=parsed_args.entry_key,
            )
            print(f"✓ Imported legacy profile into baseline. SHA-256: {baseline.sha256}")
            sys.exit(0)

        elif parsed_args.command == "audit":
            report = audit_drift(base_dir=target_path, strict=parsed_args.strict)
            report_dict = report.to_dict()

            if parsed_args.json:
                print(json.dumps(report_dict, indent=2, ensure_ascii=False))
            else:
                status_symbol = "✓" if report.status == "pass" else ("⚠️" if report.status == "warning" else "❌")
                print(f"{status_symbol} Design DNA Audit Status: {report.status.upper()}")
                print(f"  Total findings: {report.summary['total_findings']} "
                      f"(Mechanical: {report.summary['mechanical']}, "
                      f"Judgment: {report.summary['judgment']}, "
                      f"Needs-Review: {report.summary['needs_review']})")
                if report.findings:
                    print("\nFindings:")
                    for f in report.findings:
                        print(f"  - [{f.type.upper()}] ({f.code}) {f.message}")

            # Exit code logic:
            if report.status == "error":
                sys.exit(1)
            elif parsed_args.strict and report.summary["total_findings"] > 0:
                sys.exit(1)
            else:
                sys.exit(0)

    except DecisionConflictError as e:
        print(f"❌ Conflict Error: {e}", file=sys.stderr)
        sys.exit(1)
    except DNAEngineError as e:
        print(f"❌ Engine Error: {e}", file=sys.stderr)
        sys.exit(1)
    except Exception as e:
        print(f"❌ Error: {e}", file=sys.stderr)
        sys.exit(1)


if __name__ == "__main__":
    main()
