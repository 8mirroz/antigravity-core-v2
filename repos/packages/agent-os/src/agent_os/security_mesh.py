"""Policy-bound security scanner selection for Agent OS.

This module deliberately plans and executes only scanners registered in the
repository configuration. It is not a general shell gateway.
"""

from __future__ import annotations

import json
import shutil
import sys
from argparse import ArgumentParser
from pathlib import Path
from typing import Any

from .approval_engine import ApprovalEngine
from .contracts import ToolInput, ToolOutput
from .observability import emit_event
from .tool_runner import ToolRunner


class SecurityMeshPolicyError(ValueError):
    """Raised when a requested security run is outside policy."""


class SecurityMesh:
    """Resolve registered scanner runs while enforcing approval boundaries."""

    CONFIG_PATH = Path("configs/security/security-mesh.json")

    def __init__(self, repo_root: Path, *, approval_engine: ApprovalEngine | None = None) -> None:
        self.repo_root = Path(repo_root).resolve()
        self.config = self._load_config()
        self.approval_engine = approval_engine or ApprovalEngine(self.repo_root)

    def _load_config(self) -> dict[str, Any]:
        path = self.repo_root / self.CONFIG_PATH
        try:
            data = json.loads(path.read_text(encoding="utf-8"))
        except FileNotFoundError as exc:
            raise SecurityMeshPolicyError(f"Security mesh config is missing: {path}") from exc
        except json.JSONDecodeError as exc:
            raise SecurityMeshPolicyError(f"Security mesh config is invalid JSON: {exc}") from exc
        if not isinstance(data, dict) or data.get("version") != "1.0":
            raise SecurityMeshPolicyError("Unsupported security mesh config version")
        return data

    def _target(self, target_id: str) -> dict[str, Any]:
        targets = self.config.get("targets", {})
        target = targets.get(target_id) if isinstance(targets, dict) else None
        if not isinstance(target, dict):
            raise SecurityMeshPolicyError(f"Unknown security target: {target_id}")
        return target

    def _phase(self, phase: str) -> dict[str, Any]:
        phases = self.config.get("phases", {})
        definition = phases.get(phase) if isinstance(phases, dict) else None
        if not isinstance(definition, dict):
            raise SecurityMeshPolicyError(f"Unknown security phase: {phase}")
        return definition

    def _approved_ticket(self, ticket_id: str | None) -> str:
        if not ticket_id:
            raise SecurityMeshPolicyError("This security phase requires an approved approval ticket")
        for ticket in self.approval_engine.list_tickets(status="approved"):
            if ticket.id == ticket_id:
                return ticket.id
        raise SecurityMeshPolicyError("The supplied approval ticket is not approved")

    def _source_roots(self, target: dict[str, Any]) -> list[str]:
        roots = target.get("source_roots", [])
        if not isinstance(roots, list) or not roots:
            raise SecurityMeshPolicyError("Security target has no source roots")
        resolved: list[str] = []
        for root in roots:
            candidate = (self.repo_root / str(root)).resolve()
            if self.repo_root not in candidate.parents:
                raise SecurityMeshPolicyError(f"Security target source root escapes workspace: {root}")
            resolved.append(candidate.relative_to(self.repo_root).as_posix())
        return resolved

    def plan(
        self,
        *,
        target_id: str,
        phase: str,
        approval_ticket_id: str | None = None,
    ) -> dict[str, Any]:
        target = self._target(target_id)
        definition = self._phase(phase)
        if phase not in target.get("allowed_phases", []):
            raise SecurityMeshPolicyError(f"Security phase '{phase}' is not allowed for target '{target_id}'")

        approved_ticket: str | None = None
        if definition.get("approval_required"):
            approved_ticket = self._approved_ticket(approval_ticket_id)

        scanners = self.config.get("scanners", {})
        steps: list[dict[str, Any]] = []
        for scanner_id in definition.get("scanner_ids", []):
            scanner = scanners.get(scanner_id) if isinstance(scanners, dict) else None
            if not isinstance(scanner, dict):
                raise SecurityMeshPolicyError(f"Security scanner is not registered: {scanner_id}")
            steps.append(
                {
                    "scanner_id": scanner_id,
                    "executable": scanner.get("executable"),
                    "mode": scanner.get("mode"),
                    "autonomy": scanner.get("autonomy"),
                }
            )

        plan = {
            "target": {"id": target_id, "source_roots": self._source_roots(target)},
            "phase": phase,
            "purpose": definition.get("purpose"),
            "authorization_required": bool(definition.get("approval_required")),
            "approval_ticket_id": approved_ticket,
            "human_supervision_required": bool(definition.get("human_supervision_required")),
            "steps": steps,
        }
        emit_event("security_scan_planned", {"component": "security_mesh", "status": "planned", "data": plan})
        return plan

    def run(
        self,
        *,
        target_id: str,
        phase: str,
        run_id: str,
        approval_ticket_id: str | None = None,
        runner: ToolRunner | None = None,
    ) -> list[ToolOutput]:
        plan = self.plan(target_id=target_id, phase=phase, approval_ticket_id=approval_ticket_id)
        if plan["human_supervision_required"]:
            raise SecurityMeshPolicyError("This security phase is human-supervised and cannot be run autonomously")

        tool_runner = runner or ToolRunner()
        outputs: list[ToolOutput] = []
        for step in plan["steps"]:
            executable = str(step["executable"] or "")
            if not executable or shutil.which(executable) is None:
                raise SecurityMeshPolicyError(f"Registered scanner is not installed: {step['scanner_id']}")
            source_roots = [str(self.repo_root / root) for root in plan["target"]["source_roots"]]
            arguments = self._arguments_for_static_scanner(step["scanner_id"], source_roots, self.repo_root)
            output = tool_runner.run(ToolInput(tool_name=executable, args=arguments, mode="read", correlation_id=run_id))
            outputs.append(output)
            emit_event(
                "security_scanner_completed",
                {
                    "run_id": run_id,
                    "component": "security_mesh",
                    "tool_name": executable,
                    "status": output.status,
                    "data": {"scanner_id": step["scanner_id"], "phase": phase, "target_id": target_id},
                },
            )
        return outputs

    @staticmethod
    def _arguments_for_static_scanner(
        scanner_id: str, source_roots: list[str], repo_root: Path
    ) -> list[str]:
        """Build fixed scanner arguments; no caller-controlled shell fragments are accepted."""
        if scanner_id == "gitleaks":
            return ["detect", "--no-git", "--redact", "--source", source_roots[0]]
        if scanner_id == "semgrep":
            return ["scan", f"--config={repo_root / 'configs/security/semgrep-rules.yml'}", "--error", *source_roots]
        if scanner_id == "osv-scanner":
            return ["--offline-vulnerabilities", "scan", "source", "--recursive", *source_roots]
        if scanner_id == "trivy":
            return ["fs", "--skip-db-update", "--scanners", "vuln,secret,misconfig", *source_roots]
        raise SecurityMeshPolicyError(
            f"Scanner '{scanner_id}' has no autonomous invocation for this target and phase"
        )


def main(argv: list[str] | None = None) -> int:
    """Expose the capability to agents without opening a generic shell surface."""
    parser = ArgumentParser(description="Plan or run a policy-bound Security Mesh phase.")
    default_repo_root = Path(__file__).resolve().parents[5]
    parser.add_argument(
        "--repo-root",
        default=str(default_repo_root),
        help="Repository root containing configs/security/security-mesh.json",
    )
    subparsers = parser.add_subparsers(dest="command", required=True)
    for command in ("plan", "run"):
        subparser = subparsers.add_parser(command)
        subparser.add_argument("--target", required=True)
        subparser.add_argument("--phase", required=True)
        subparser.add_argument("--approval-ticket")
        if command == "run":
            subparser.add_argument("--run-id", required=True)
    args = parser.parse_args(argv)

    try:
        mesh = SecurityMesh(Path(args.repo_root))
        if args.command == "plan":
            result: Any = mesh.plan(
                target_id=args.target,
                phase=args.phase,
                approval_ticket_id=args.approval_ticket,
            )
        else:
            outputs = mesh.run(
                target_id=args.target,
                phase=args.phase,
                run_id=args.run_id,
                approval_ticket_id=args.approval_ticket,
            )
            result = {"status": "ok" if all(row.status == "ok" for row in outputs) else "error", "outputs": [row.to_dict() for row in outputs]}
        print(json.dumps(result, ensure_ascii=False, indent=2))
        return 0 if args.command == "plan" or result["status"] == "ok" else 1
    except SecurityMeshPolicyError as exc:
        print(f"security-mesh policy error: {exc}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
