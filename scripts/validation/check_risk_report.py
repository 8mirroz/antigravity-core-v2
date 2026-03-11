#!/usr/bin/env python3
from __future__ import annotations

import re
import sys
from pathlib import Path

REQUIRED_SECTIONS = [
    "Report Metadata",
    "Risk Register",
    "Evidence Index",
    "Status Summary",
    "Delta Log",
    "Open Questions / Data Gaps",
]

RISK_COLUMNS = [
    "risk_id",
    "title",
    "severity",
    "likelihood",
    "impact",
    "evidence_ref",
    "owner",
    "mitigation",
    "status",
    "acceptance_check",
    "last_updated",
]

EVIDENCE_COLUMNS = ["evidence_id", "source", "command", "observed_result"]
DELTA_COLUMNS = ["date", "changed_risks", "change_type", "reason", "evidence_refs"]

SEVERITY_ALLOWED = {"P0", "P1", "P2", "P3"}
LIKELIHOOD_ALLOWED = {"low", "medium", "high"}
STATUS_ALLOWED = {"open", "in_progress", "mitigated", "accepted", "deferred"}
CHANGE_TYPES = {"new", "update", "close", "reopen"}

RISK_ID_RE = re.compile(r"^R-\d{3}$")
EVIDENCE_ID_RE = re.compile(r"^E-\d{3}$")
DATE_RE = re.compile(r"^\d{4}-\d{2}-\d{2}$")


class ValidationError(Exception):
    pass


def _split_refs(value: str) -> list[str]:
    parts = re.split(r"[;,]", value)
    return [p.strip() for p in parts if p.strip()]


def _find_heading_indices(lines: list[str], key: str) -> list[int]:
    idxs: list[int] = []
    key_lower = key.lower()
    for i, line in enumerate(lines):
        if re.match(r"^#{1,6}\s+", line) and key_lower in line.lower():
            idxs.append(i)
    return idxs


def _extract_table(lines: list[str], start_idx: int) -> tuple[list[str] | None, list[list[str]], int]:
    i = start_idx + 1
    while i < len(lines):
        line = lines[i].strip()
        if re.match(r"^#{1,6}\s+", line):
            return None, [], i
        if line.startswith("|"):
            header = [c.strip() for c in line.strip("|").split("|")]
            if i + 1 >= len(lines):
                return header, [], i + 1
            sep = lines[i + 1].strip()
            if not sep.startswith("|"):
                i += 1
                continue
            rows: list[list[str]] = []
            j = i + 2
            while j < len(lines):
                row = lines[j].rstrip()
                if not row.startswith("|") or row.strip() == "":
                    break
                if re.match(r"^#{1,6}\s+", row):
                    break
                cells = [c.strip() for c in row.strip("|").split("|")]
                rows.append(cells)
                j += 1
            return header, rows, j
        i += 1
    return None, [], len(lines)


def _require_columns(header: list[str], required: list[str], ctx: str) -> dict[str, int]:
    lowered = [h.strip().lower() for h in header]
    mapping: dict[str, int] = {}
    missing = []
    for col in required:
        if col in lowered:
            mapping[col] = lowered.index(col)
        else:
            missing.append(col)
    if missing:
        raise ValidationError(f"{ctx}: missing columns: {', '.join(missing)}")
    return mapping


def _validate_risk_register(rows: list[list[str]], header: list[str], evidence_ids: set[str]) -> None:
    idx = _require_columns(header, RISK_COLUMNS, "Risk Register")
    seen: set[str] = set()

    for row in rows:
        if len(row) < len(header):
            raise ValidationError("Risk Register: row has fewer cells than header")
        risk_id = row[idx["risk_id"]].strip()
        if not RISK_ID_RE.match(risk_id):
            raise ValidationError(f"Risk Register: invalid risk_id '{risk_id}'")
        if risk_id in seen:
            raise ValidationError(f"Risk Register: duplicate risk_id '{risk_id}'")
        seen.add(risk_id)

        severity = row[idx["severity"]].strip()
        if severity not in SEVERITY_ALLOWED:
            raise ValidationError(f"Risk Register: invalid severity '{severity}' for {risk_id}")

        likelihood = row[idx["likelihood"]].strip()
        if likelihood not in LIKELIHOOD_ALLOWED:
            raise ValidationError(f"Risk Register: invalid likelihood '{likelihood}' for {risk_id}")

        status = row[idx["status"]].strip()
        if status not in STATUS_ALLOWED:
            raise ValidationError(f"Risk Register: invalid status '{status}' for {risk_id}")

        last_updated = row[idx["last_updated"]].strip()
        if not DATE_RE.match(last_updated):
            raise ValidationError(f"Risk Register: invalid last_updated '{last_updated}' for {risk_id}")

        evidence_ref = row[idx["evidence_ref"]].strip()
        refs = _split_refs(evidence_ref)
        if len(refs) < 2:
            raise ValidationError(f"Risk Register: {risk_id} must reference at least 2 evidence IDs")
        for ref in refs:
            if not EVIDENCE_ID_RE.match(ref):
                raise ValidationError(f"Risk Register: invalid evidence_ref '{ref}' for {risk_id}")
            if ref not in evidence_ids:
                raise ValidationError(f"Risk Register: evidence_ref '{ref}' not found in Evidence Index")

        for col in ("title", "impact", "owner", "mitigation", "acceptance_check"):
            if not row[idx[col]].strip():
                raise ValidationError(f"Risk Register: empty '{col}' for {risk_id}")


def _validate_evidence_index(rows: list[list[str]], header: list[str]) -> set[str]:
    idx = _require_columns(header, EVIDENCE_COLUMNS, "Evidence Index")
    seen: set[str] = set()
    for row in rows:
        if len(row) < len(header):
            raise ValidationError("Evidence Index: row has fewer cells than header")
        evidence_id = row[idx["evidence_id"]].strip()
        if not EVIDENCE_ID_RE.match(evidence_id):
            raise ValidationError(f"Evidence Index: invalid evidence_id '{evidence_id}'")
        if evidence_id in seen:
            raise ValidationError(f"Evidence Index: duplicate evidence_id '{evidence_id}'")
        seen.add(evidence_id)
        for col in ("source", "command", "observed_result"):
            if not row[idx[col]].strip():
                raise ValidationError(f"Evidence Index: empty '{col}' for {evidence_id}")
    return seen


def _validate_delta_log(rows: list[list[str]], header: list[str], risk_ids: set[str], evidence_ids: set[str]) -> None:
    idx = _require_columns(header, DELTA_COLUMNS, "Delta Log")
    for row in rows:
        if len(row) < len(header):
            raise ValidationError("Delta Log: row has fewer cells than header")
        date = row[idx["date"]].strip()
        if not DATE_RE.match(date):
            raise ValidationError(f"Delta Log: invalid date '{date}'")
        change_type = row[idx["change_type"]].strip()
        if change_type not in CHANGE_TYPES:
            raise ValidationError(f"Delta Log: invalid change_type '{change_type}'")
        changed_risks = _split_refs(row[idx["changed_risks"]].strip())
        if not changed_risks:
            raise ValidationError("Delta Log: changed_risks must list at least one risk_id")
        for risk_id in changed_risks:
            if not RISK_ID_RE.match(risk_id):
                raise ValidationError(f"Delta Log: invalid risk_id '{risk_id}'")
            if risk_id not in risk_ids:
                raise ValidationError(f"Delta Log: risk_id '{risk_id}' not found in Risk Register")
        evidence_refs = _split_refs(row[idx["evidence_refs"]].strip())
        if not evidence_refs:
            raise ValidationError("Delta Log: evidence_refs must list at least one evidence ID")
        for ref in evidence_refs:
            if not EVIDENCE_ID_RE.match(ref):
                raise ValidationError(f"Delta Log: invalid evidence_ref '{ref}'")
            if ref not in evidence_ids:
                raise ValidationError(f"Delta Log: evidence_ref '{ref}' not found in Evidence Index")


def main() -> int:
    if len(sys.argv) != 2:
        print("Usage: check_risk_report.py <path-to-00_RISK_REPORT.md>")
        return 2

    path = Path(sys.argv[1])
    if not path.exists():
        print(f"File not found: {path}")
        return 2

    lines = path.read_text(encoding="utf-8").splitlines()

    errors: list[str] = []
    for section in REQUIRED_SECTIONS:
        if not _find_heading_indices(lines, section):
            errors.append(f"Missing required section heading containing: '{section}'")

    def _table_or_error(section_key: str) -> tuple[list[str], list[list[str]]]:
        idxs = _find_heading_indices(lines, section_key)
        if not idxs:
            raise ValidationError(f"Missing section: {section_key}")
        header, rows, _ = _extract_table(lines, idxs[0])
        if not header:
            raise ValidationError(f"{section_key}: no table found")
        return header, rows

    try:
        evidence_header, evidence_rows = _table_or_error("Evidence Index")
        evidence_ids = _validate_evidence_index(evidence_rows, evidence_header)
        risk_header, risk_rows = _table_or_error("Risk Register")
        _validate_risk_register(risk_rows, risk_header, evidence_ids)
        risk_ids = {row[risk_header.index("risk_id")].strip() for row in risk_rows}
        delta_header, delta_rows = _table_or_error("Delta Log")
        _validate_delta_log(delta_rows, delta_header, risk_ids, evidence_ids)
    except ValidationError as exc:
        errors.append(str(exc))

    if errors:
        for err in errors:
            print(f"ERROR: {err}")
        return 1

    print("OK: risk report structure validated")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
