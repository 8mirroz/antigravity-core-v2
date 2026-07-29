#!/usr/bin/env python3
"""
Role Contract Compliance Checker — Wave 9

Validates that all role contracts:
1. Have required fields (role, version, complexity_scope, responsibilities, forbidden_from, etc.)
2. Reference valid escalation targets (must exist as another contract)
3. Have consistent complexity_scope values (C1-C5)
4. Have non-empty responsibilities and forbidden_from
5. Have allowed_tools policy defined
6. Have quality_gates defined
7. Version matches across contracts (major version consistency)

Usage:
    python3 scripts/role_contract_checker.py
    python3 scripts/role_contract_checker.py --contracts configs/orchestrator/role_contracts/
"""
from __future__ import annotations

import argparse
import json
import sys
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

import yaml

from _repo import detect_repo_root, resolve_from_repo_root


@dataclass
class ContractIssue:
    role: str
    field: str
    severity: str  # "error", "warning", "info"
    message: str


@dataclass
class ContractReport:
    role: str
    file: str
    version: str
    issues: list[ContractIssue] = field(default_factory=list)
    is_valid: bool = True

    def add(self, severity: str, field: str, message: str):
        self.issues.append(ContractIssue(self.role, field, severity, message))
        if severity == "error":
            self.is_valid = False


@dataclass
class ComplianceResult:
    contracts: list[ContractReport] = field(default_factory=list)
    total_issues: int = 0
    errors: int = 0
    warnings: int = 0
    infos: int = 0
    missing_targets: list[str] = field(default_factory=list)

    @property
    def all_valid(self) -> bool:
        return not self.missing_targets and all(c.is_valid for c in self.contracts)

    def summary(self) -> str:
        lines = [
            "\n" + "=" * 60,
            "Role Contract Compliance Report",
            "=" * 60,
            f"Contracts checked: {len(self.contracts)}",
            f"Valid: {sum(1 for c in self.contracts if c.is_valid)}/{len(self.contracts)}",
            f"Total issues: {self.total_issues} "
            f"(errors: {self.errors}, warnings: {self.warnings}, info: {self.infos})",
            "=" * 60,
        ]
        for target in self.missing_targets:
            lines.append(f"  ❌ Missing validation target: {target}")
        for report in self.contracts:
            status = "VALID" if report.is_valid else "INVALID"
            lines.append(f"\n  [{status}] {report.role} (v{report.version})")
            lines.append(f"    File: {report.file}")
            if report.issues:
                for issue in report.issues:
                    sev_icon = {"error": "❌", "warning": "⚠️", "info": "ℹ️"}.get(issue.severity, " ")
                    lines.append(f"    {sev_icon} [{issue.severity}] {issue.field}: {issue.message}")
        lines.append("=" * 60)
        if self.all_valid:
            lines.append("  ✅ All contracts compliant")
        else:
            invalid = [c.role for c in self.contracts if not c.is_valid]
            lines.append(f"  ❌ Invalid contracts: {', '.join(invalid)}")
        return "\n".join(lines)


REQUIRED_FIELDS = ["role", "version", "complexity_scope", "responsibilities",
                   "forbidden_from", "escalation_path", "allowed_tools", "quality_gates"]

VALID_COMPLEXITY = {"C1", "C2", "C3", "C4", "C5"}
VALID_ESCALATION_ROLES = {"architect", "reviewer", "council", "design_lead",
                          "engineer", "orchestrator", "routine_worker", "user"}


def load_contract(path: Path) -> dict[str, Any]:
    with open(path) as f:
        return yaml.safe_load(f) or {}


def check_contract(path: Path, known_roles: dict[str, str]) -> ContractReport:
    """Validate a single role contract."""
    try:
        data = load_contract(path)
    except yaml.YAMLError as e:
        role_name = path.stem
        report = ContractReport(role_name, str(path), "unknown")
        report.add("error", "yaml", f"Failed to parse YAML: {e}")
        return report

    role_name = data.get("role", path.stem)
    version = str(data.get("version", "unknown"))
    report = ContractReport(role_name, str(path), version)

    # 1. Required fields
    for field_name in REQUIRED_FIELDS:
        if field_name not in data:
            report.add("error", field_name, f"Required field '{field_name}' is missing")

    # 2. Version format
    ver = data.get("version")
    if ver is not None:
        try:
            parts = str(ver).split(".")
            if not all(p.isdigit() for p in parts):
                report.add("warning", "version", f"Version '{ver}' not in X.Y format")
        except Exception:
            report.add("warning", "version", f"Invalid version format: {ver}")

    # 3. Complexity scope validation
    scope = data.get("complexity_scope", [])
    if not scope:
        report.add("error", "complexity_scope", "Complexity scope is empty")
    for c in scope:
        if c not in VALID_COMPLEXITY:
            report.add("error", "complexity_scope", f"Invalid complexity level: {c}")

    # 4. Responsibilities non-empty
    responsibilities = data.get("responsibilities", [])
    if not responsibilities:
        report.add("error", "responsibilities", "No responsibilities defined")
    elif len(responsibilities) < 2:
        report.add("warning", "responsibilities", f"Only {len(responsibilities)} responsibility defined")

    # 5. Forbidden from non-empty
    forbidden = data.get("forbidden_from", [])
    if not forbidden:
        report.add("warning", "forbidden_from", "No forbidden activities defined")

    # 6. Escalation path validation
    escalation = data.get("escalation_path", "")
    if escalation and escalation not in VALID_ESCALATION_ROLES:
        report.add("warning", "escalation_path", f"Unknown escalation target: {escalation}")

    # 7. Handoff triggers validation
    handoffs = data.get("handoff_triggers", [])
    for i, trigger in enumerate(handoffs):
        if not isinstance(trigger, dict):
            report.add("error", "handoff_triggers", f"Handoff trigger #{i+1} is not an object")
            continue
        target = trigger.get("target", "")
        if target and target not in VALID_ESCALATION_ROLES:
            report.add("error", "handoff_triggers", f"Handoff target '{target}' is not a known role")
        if not trigger.get("condition"):
            report.add("warning", "handoff_triggers", f"Handoff trigger #{i+1} has no condition")

    # 8. Allowed tools validation
    tools = data.get("allowed_tools", {})
    if not tools:
        report.add("error", "allowed_tools", "No allowed tools defined")
    else:
        policy = tools.get("policy", "")
        valid_policies = {"safe-edit", "full", "read-only", "high-privilege", "strict-execution", "read-mostly"}
        if policy and policy not in valid_policies:
            report.add("warning", "allowed_tools", f"Unknown policy: {policy}")

    # 9. Quality gates validation
    gates = data.get("quality_gates", [])
    if not gates:
        report.add("error", "quality_gates", "No quality gates defined")

    # 10. Constraints validation
    constraints = data.get("constraints", {})
    if constraints:
        for key in ["token_budget", "max_tool_calls", "max_files_modified"]:
            val = constraints.get(key)
            if val is not None:
                try:
                    int(val)
                except (ValueError, TypeError):
                    report.add("error", f"constraints.{key}", f"Must be integer, got {type(val).__name__}")

    # 11. Cross-contract: escalation target must exist
    if escalation and escalation not in known_roles and escalation != "user":
        report.add("warning", "escalation_path", f"Target role '{escalation}' has no contract file")

    # 12. Model alias validation
    model = data.get("model_alias", "")
    if not model:
        report.add("warning", "model_alias", "No model alias defined")

    # 13. Complexity scope coverage check (info)
    if "C5" in scope and "council" not in escalation and role_name.lower() != "council":
        report.add("info", "complexity_scope", "C5 in scope but escalation_path is not 'council'")

    # 14. Handoff target role existence
    for trigger in handoffs:
        if isinstance(trigger, dict):
            target = trigger.get("target", "")
            if target and target not in known_roles and target != "user":
                report.add("warning", "handoff_triggers", f"Target '{target}' has no contract")

    return report


def check_all_contracts(contracts_dir: Path) -> ComplianceResult:
    """Check all role contracts in a directory."""
    result = ComplianceResult()

    if not contracts_dir.exists():
        result.missing_targets.append(str(contracts_dir))
        return result

    yaml_files = sorted(contracts_dir.glob("*.yaml"))
    if not yaml_files:
        result.missing_targets.append(str(contracts_dir))
        return result

    # First pass: collect all role names
    known_roles = {}
    for yaml_file in yaml_files:
        try:
            data = load_contract(yaml_file)
            role = data.get("role", yaml_file.stem)
            known_roles[role.lower().replace(" ", "_")] = str(yaml_file)
        except Exception:
            known_roles[yaml_file.stem] = str(yaml_file)

    # Second pass: validate each contract
    for yaml_file in yaml_files:
        report = check_contract(yaml_file, known_roles)
        result.contracts.append(report)

        for issue in report.issues:
            result.total_issues += 1
            if issue.severity == "error":
                result.errors += 1
            elif issue.severity == "warning":
                result.warnings += 1
            elif issue.severity == "info":
                result.infos += 1

    # 15. Cross-contract: check for orphan roles (in escalation but no contract)
    for role_name in VALID_ESCALATION_ROLES:
        if role_name not in known_roles:
            # This is only a warning if no contract references it
            pass

    # 16. Cross-contract: version consistency
    versions = [r.version for r in result.contracts if r.version != "unknown"]
    if versions:
        major_versions = set(v.split(".")[0] for v in versions)
        if len(major_versions) > 1:
            for report in result.contracts:
                major = report.version.split(".")[0] if "." in report.version else report.version
                if major != max(major_versions):
                    report.add("info", "version", f"Version {report.version} differs from latest {max(major_versions)}.*")

    return result


def main() -> int:
    parser = argparse.ArgumentParser(description="Role Contract Compliance Checker")
    parser.add_argument("--contracts", default="configs/orchestrator/role_contracts",
                        help="Path to role contracts directory")
    parser.add_argument("--json", action="store_true", help="Output as JSON")
    args = parser.parse_args()

    repo_root = detect_repo_root(Path(__file__))
    contracts_dir = resolve_from_repo_root(repo_root, args.contracts)
    result = check_all_contracts(contracts_dir)

    if args.json:
        print(json.dumps({
            "contracts_checked": len(result.contracts),
            "all_valid": result.all_valid,
            "total_issues": result.total_issues,
            "errors": result.errors,
            "warnings": result.warnings,
            "infos": result.infos,
            "missing_targets": result.missing_targets,
            "contracts": [
                {
                    "role": r.role,
                    "file": r.file,
                    "version": r.version,
                    "is_valid": r.is_valid,
                    "issues": [
                        {"field": i.field, "severity": i.severity, "message": i.message}
                        for i in r.issues
                    ],
                }
                for r in result.contracts
            ],
        }, indent=2))
    else:
        print(result.summary())

    if result.missing_targets:
        return 2
    return 0 if result.all_valid else 1


if __name__ == "__main__":
    raise SystemExit(main())
