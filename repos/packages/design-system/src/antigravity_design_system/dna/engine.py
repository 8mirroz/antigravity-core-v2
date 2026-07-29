"""Core engine implementing Two-layer Client Design DNA operations."""

import copy
from datetime import datetime, timezone
import json
import os
import re
import uuid
from typing import Any, Dict, List, Optional, Set, Tuple

from .adapters import import_from_legacy_registry, normalize_external_dna
from .models import (
    AuditFinding,
    AuditReport,
    BaselineDNA,
    DecisionRecord,
    EffectiveDNA,
    FeedbackEvent,
    ImplementationMapping,
)
from .storage import (
    append_decision,
    append_feedback_event,
    compute_baseline_sha256,
    get_design_path,
    load_baseline,
    load_decisions,
    load_effective,
    load_feedback_events,
    load_implementation,
    save_baseline,
    save_effective,
    save_implementation,
)


class DNAEngineError(Exception):
    """Base exception for DNA engine errors."""
    pass


class DecisionConflictError(DNAEngineError):
    """Raised when approving a decision conflicts with an existing approved decision."""
    pass


def _get_nested_value(data: Dict[str, Any], path: str) -> Tuple[bool, Any]:
    """Retrieves a nested value from a dictionary using dot-separated key path."""
    parts = path.strip(".").split(".")
    curr = data
    for part in parts:
        if isinstance(curr, dict) and part in curr:
            curr = curr[part]
        else:
            return False, None
    return True, curr


def _set_nested_value(data: Dict[str, Any], path: str, value: Any) -> None:
    """Sets a nested value in a dictionary using dot-separated key path, creating parent dicts if needed."""
    parts = path.strip(".").split(".")
    curr = data
    for part in parts[:-1]:
        if part not in curr or not isinstance(curr[part], dict):
            curr[part] = {}
        curr = curr[part]
    curr[parts[-1]] = value


def extract_patch_paths(patch: Dict[str, Any]) -> Set[str]:
    """Extracts target dot-separated paths affected by a decision patch."""
    paths = set()
    if not isinstance(patch, dict):
        return paths

    # JSON Patch object: {"op": "replace", "path": "tokens.colors.primary.hex", "value": "..."}
    if "path" in patch:
        raw_path = str(patch["path"]).strip("/")
        normalized = raw_path.replace("/", ".")
        paths.add(normalized)
        return paths

    # Batch dictionary of paths: {"tokens.colors.primary.hex": "#123456"}
    for key in patch.keys():
        paths.add(key)
    return paths


def apply_patch(data: Dict[str, Any], patch: Dict[str, Any]) -> Dict[str, Any]:
    """Applies a structured patch to a data dictionary."""
    result = copy.deepcopy(data)
    if not patch:
        return result

    # JSON Patch standard operation object
    if "op" in patch and "path" in patch:
        op = patch.get("op", "replace")
        raw_path = str(patch["path"]).strip("/").replace("/", ".")
        value = patch.get("value")
        if op in ("add", "replace"):
            _set_nested_value(result, raw_path, value)
        elif op == "remove":
            parts = raw_path.split(".")
            found, parent = _get_nested_value(result, ".".join(parts[:-1]))
            if found and isinstance(parent, dict) and parts[-1] in parent:
                del parent[parts[-1]]
        return result

    # Key-value dictionary patch
    for key, value in patch.items():
        _set_nested_value(result, key, value)

    return result


def init_profile(
    base_dir: str,
    baseline_source: Optional[Dict[str, Any]] = None,
    legacy_source: Optional[Dict[str, Any]] = None,
    entry_key: Optional[str] = None,
    code_paths: Optional[List[str]] = None,
    custom_mappings: Optional[Dict[str, str]] = None,
) -> Tuple[BaselineDNA, EffectiveDNA, ImplementationMapping]:
    """Initializes .design/ profile directory with baseline, effective DNA, and implementation mapping."""
    if legacy_source is not None:
        baseline = import_from_legacy_registry(legacy_source, entry_key=entry_key)
    elif baseline_source is not None:
        baseline = normalize_external_dna(baseline_source)
    else:
        # Default baseline template
        now = datetime.now(timezone.utc).isoformat()
        default_tokens = {
            "colors": {
                "primary": {"hex": "#0F172A", "role": "Primary UI color"},
                "secondary": {"hex": "#475569", "role": "Secondary UI color"},
                "accent": {"hex": "#3B82F6", "role": "Accent CTA color"},
                "background": {"hex": "#FFFFFF", "role": "Surface background"},
            },
            "typography": {
                "font_family": "Inter, system-ui, sans-serif",
                "font_sizes": {"sm": "0.875rem", "base": "1rem", "lg": "1.125rem", "xl": "1.25rem"},
            },
            "radii": {"sm": "4px", "md": "8px", "lg": "12px"},
            "shadows": {"sm": "0 1px 2px rgba(0,0,0,0.05)", "md": "0 4px 6px rgba(0,0,0,0.1)"},
            "spacing": {"4": "16px", "8": "32px", "12": "48px"},
        }
        visual_lang = {"vibe": "Modern, minimal, accessible"}
        sha256 = compute_baseline_sha256(default_tokens, visual_lang, {}, {})
        baseline = BaselineDNA(
            version="1.0",
            captured_at=now,
            sha256=sha256,
            sources=[{"type": "default_template", "reference": "agds-dna-init"}],
            tokens=default_tokens,
            visual_language=visual_lang,
            effects={},
            components={},
        )

    save_baseline(base_dir, baseline)

    # Ensure jsonl files exist
    design_dir = get_design_path(base_dir)
    feedback_path = os.path.join(design_dir, "feedback-events.jsonl")
    decisions_path = os.path.join(design_dir, "decisions.jsonl")
    if not os.path.exists(feedback_path):
        with open(feedback_path, "w", encoding="utf-8") as f:
            pass
    if not os.path.exists(decisions_path):
        with open(decisions_path, "w", encoding="utf-8") as f:
            pass

    # Build initial effective profile
    effective = build_effective(base_dir)

    # Setup implementation mapping
    default_mappings = {
        "tokens.colors.primary.hex": "--color-primary",
        "tokens.colors.secondary.hex": "--color-secondary",
        "tokens.colors.accent.hex": "--color-accent",
        "tokens.colors.background.hex": "--color-background",
        "tokens.radii.sm": "--radius-sm",
        "tokens.radii.md": "--radius-md",
        "tokens.radii.lg": "--radius-lg",
    }
    if custom_mappings:
        default_mappings.update(custom_mappings)

    effective_tree = {"tokens": effective.tokens, "visual_language": effective.visual_language}
    supported_mappings = {
        token_path: css_var
        for token_path, css_var in default_mappings.items()
        if _get_nested_value(effective_tree, token_path)[0]
    }
    if custom_mappings:
        supported_mappings.update(custom_mappings)

    mapping = ImplementationMapping(
        version="1.0",
        code_paths=code_paths or ["src/styles/theme.css"],
        mappings=supported_mappings,
    )
    save_implementation(base_dir, mapping)

    return baseline, effective, mapping


def record_feedback(
    base_dir: str,
    author: str,
    scope: str,
    feedback: str,
    evidence: Optional[str] = None,
) -> FeedbackEvent:
    """Records a new feedback event in .design/feedback-events.jsonl."""
    if not feedback or not feedback.strip():
        raise ValueError("Feedback content cannot be empty.")
    if not author or not author.strip():
        raise ValueError("Author must be specified for feedback events.")

    event = FeedbackEvent(
        id=f"fb-{uuid.uuid4().hex[:8]}",
        timestamp=datetime.now(timezone.utc).isoformat(),
        author=author.strip(),
        scope=scope.strip() if scope else "general",
        feedback=feedback.strip(),
        evidence=evidence.strip() if evidence else None,
    )
    append_feedback_event(base_dir, event)
    return event


def propose_decision(
    base_dir: str,
    author: str,
    scope: str,
    patch: Dict[str, Any],
    feedback_id: Optional[str] = None,
    supersedes: Optional[List[str]] = None,
    reason: Optional[str] = None,
) -> DecisionRecord:
    """Proposes a design decision with an explicit verifiable patch."""
    if not patch or not isinstance(patch, dict):
        raise ValueError("Decision proposals require an explicit, structured JSON patch dictionary.")
    if not author or not author.strip():
        raise ValueError("Author must be specified for decision proposals.")

    record = DecisionRecord(
        id=f"dec-{uuid.uuid4().hex[:8]}",
        timestamp=datetime.now(timezone.utc).isoformat(),
        status="proposed",
        author=author.strip(),
        approver=None,
        scope=scope.strip() if scope else "tokens",
        feedback_id=feedback_id,
        patch=patch,
        supersedes=supersedes or [],
        reason=reason,
    )
    append_decision(base_dir, record)
    return record


def approve_decision(
    base_dir: str,
    decision_id: str,
    approver: str,
    supersedes: Optional[List[str]] = None,
) -> DecisionRecord:
    """Approves a proposed decision if there are no unhandled conflicts."""
    if not approver or not approver.strip():
        raise ValueError("Approver must be specified when approving a decision.")

    all_records = load_decisions(base_dir)
    target_proposals = [r for r in all_records if r.id == decision_id and r.status == "proposed"]
    if not target_proposals:
        raise DNAEngineError(f"Proposal ID '{decision_id}' not found or not in 'proposed' state.")

    proposal = target_proposals[-1]
    proposal_paths = extract_patch_paths(proposal.patch)

    # Determine all previously approved decisions and their paths
    approved_records: Dict[str, DecisionRecord] = {}
    for r in all_records:
        if r.status == "approved":
            approved_records[r.id] = r
        elif r.status == "rejected" and r.id in approved_records:
            del approved_records[r.id]

    effective_supersedes = set(proposal.supersedes or [])
    if supersedes:
        effective_supersedes.update(supersedes)

    # Check conflict with existing active approved decisions
    for app_id, app_rec in list(approved_records.items()):
        if app_id in effective_supersedes:
            continue
        app_paths = extract_patch_paths(app_rec.patch)
        intersection = proposal_paths.intersection(app_paths)
        if intersection:
            raise DecisionConflictError(
                f"Cannot approve decision '{decision_id}': conflicts with approved decision '{app_id}' "
                f"on path(s) {sorted(list(intersection))}. Explicitly specify supersedes=['{app_id}'] to resolve conflict."
            )

    approved_record = DecisionRecord(
        id=proposal.id,
        timestamp=datetime.now(timezone.utc).isoformat(),
        status="approved",
        author=proposal.author,
        approver=approver.strip(),
        scope=proposal.scope,
        feedback_id=proposal.feedback_id,
        patch=proposal.patch,
        supersedes=sorted(list(effective_supersedes)),
        reason=proposal.reason,
    )
    append_decision(base_dir, approved_record)
    build_effective(base_dir)
    return approved_record


def reject_decision(
    base_dir: str,
    decision_id: str,
    author: str,
    reason: Optional[str] = None,
) -> DecisionRecord:
    """Rejects a proposed decision record."""
    all_records = load_decisions(base_dir)
    target = [r for r in all_records if r.id == decision_id]
    if not target:
        raise DNAEngineError(f"Decision ID '{decision_id}' not found.")

    last_record = target[-1]
    rejected_record = DecisionRecord(
        id=last_record.id,
        timestamp=datetime.now(timezone.utc).isoformat(),
        status="rejected",
        author=last_record.author,
        approver=author.strip(),
        scope=last_record.scope,
        feedback_id=last_record.feedback_id,
        patch=last_record.patch,
        supersedes=last_record.supersedes,
        reason=reason or "Rejected by reviewer",
    )
    append_decision(base_dir, rejected_record)
    return rejected_record


def build_effective(base_dir: str) -> EffectiveDNA:
    """Deterministically builds effective-design-dna.json from baseline + active approved decisions."""
    baseline = load_baseline(base_dir)
    decisions = load_decisions(base_dir)

    # Track decision status per decision_id
    decision_map: Dict[str, DecisionRecord] = {}
    for record in decisions:
        decision_map[record.id] = record

    # Filter approved decisions
    approved_ids = [
        decision_id
        for decision_id, record in decision_map.items()
        if record.status == "approved"
    ]

    # Calculate active set, removing superseded decisions
    superseded_set: Set[str] = set()
    for dec_id in approved_ids:
        rec = decision_map[dec_id]
        if rec.supersedes:
            superseded_set.update(rec.supersedes)

    active_approved_ids = [dec_id for dec_id in approved_ids if dec_id not in superseded_set]

    # Combine baseline layers
    effective_data = {
        "tokens": copy.deepcopy(baseline.tokens),
        "visual_language": copy.deepcopy(baseline.visual_language),
        "effects": copy.deepcopy(baseline.effects),
        "components": copy.deepcopy(baseline.components),
    }

    # Sequentially apply patches from active approved decisions
    for dec_id in active_approved_ids:
        rec = decision_map[dec_id]
        if rec.patch:
            effective_data = apply_patch(effective_data, rec.patch)

    now = datetime.now(timezone.utc).isoformat()
    effective = EffectiveDNA(
        version=baseline.version,
        built_at=now,
        baseline_sha256=baseline.sha256,
        approved_decisions=active_approved_ids,
        tokens=effective_data.get("tokens", {}),
        visual_language=effective_data.get("visual_language", {}),
        effects=effective_data.get("effects", {}),
        components=effective_data.get("components", {}),
    )

    save_effective(base_dir, effective)
    return effective


def import_legacy_profile(base_dir: str, legacy_path: str, entry_key: Optional[str] = None) -> BaselineDNA:
    """One-time import of legacy profile into .design/ baseline."""
    if not os.path.exists(legacy_path):
        raise FileNotFoundError(f"Legacy profile file not found: {legacy_path}")
    with open(legacy_path, "r", encoding="utf-8") as f:
        legacy_data = json.load(f)

    baseline, _, _ = init_profile(base_dir, legacy_source=legacy_data, entry_key=entry_key)
    return baseline


def audit_drift(base_dir: str, strict: bool = False) -> AuditReport:
    """Performs drift analysis between effective DNA, decisions, and implementation code."""
    findings: List[AuditFinding] = []
    design_dir = get_design_path(base_dir)

    # Step 1: Validate profile file existence and readability
    required_files = ["design-dna.json", "effective-design-dna.json", "implementation.json"]
    for req in required_files:
        full_p = os.path.join(design_dir, req)
        if not os.path.exists(full_p):
            findings.append(
                AuditFinding(
                    type="mechanical",
                    code="MISSING_PROFILE_FILE",
                    path=full_p,
                    mapping=None,
                    expected="File exists",
                    actual="File missing",
                    message=f"Required design DNA file '{req}' is missing.",
                )
            )

    if findings:
        return AuditReport(
            status="error",
            summary={"total_findings": len(findings), "mechanical": len(findings), "judgment": 0, "needs_review": 0},
            findings=findings,
        )

    try:
        baseline = load_baseline(base_dir)
        effective = load_effective(base_dir)
        implementation = load_implementation(base_dir)
        feedback_events = load_feedback_events(base_dir)
        decisions = load_decisions(base_dir)
    except Exception as e:
        findings.append(
            AuditFinding(
                type="mechanical",
                code="PROFILE_READ_ERROR",
                path=design_dir,
                mapping=None,
                expected="Valid JSON profile",
                actual=str(e),
                message=f"Failed to parse design DNA profile: {e}",
            )
        )
        return AuditReport(
            status="error",
            summary={"total_findings": 1, "mechanical": 1, "judgment": 0, "needs_review": 0},
            findings=findings,
        )

    # Step 2: Mechanical check — test if effective DNA is up-to-date with baseline + active approved decisions
    expected_effective_data = {
        "tokens": copy.deepcopy(baseline.tokens),
        "visual_language": copy.deepcopy(baseline.visual_language),
        "effects": copy.deepcopy(baseline.effects),
        "components": copy.deepcopy(baseline.components),
    }
    decision_map = {r.id: r for r in decisions}
    approved_ids = [
        decision_id
        for decision_id, record in decision_map.items()
        if record.status == "approved"
    ]

    superseded_set = set()
    for dec_id in approved_ids:
        if decision_map[dec_id].supersedes:
            superseded_set.update(decision_map[dec_id].supersedes)
    active_ids = [d for d in approved_ids if d not in superseded_set]

    for dec_id in active_ids:
        rec = decision_map[dec_id]
        if rec.patch:
            expected_effective_data = apply_patch(expected_effective_data, rec.patch)

    if effective.tokens != expected_effective_data["tokens"]:
        findings.append(
            AuditFinding(
                type="mechanical",
                code="OUTDATED_EFFECTIVE_PROFILE",
                path=os.path.join(design_dir, "effective-design-dna.json"),
                mapping=None,
                expected=expected_effective_data["tokens"],
                actual=effective.tokens,
                message="Effective profile tokens do not match baseline + approved decision patches.",
            )
        )

    # Step 3: Mechanical check — inspect code paths and mapped CSS properties
    css_property_pattern = re.compile(r"(--[\w-]+)\s*:\s*([^;]+);")
    code_css_vars: Dict[str, Dict[str, str]] = {}  # filepath -> {var_name: value}

    for code_path in implementation.code_paths:
        abs_code_path = os.path.abspath(os.path.join(base_dir, code_path))
        if os.path.isfile(abs_code_path):
            with open(abs_code_path, "r", encoding="utf-8") as f:
                content = f.read()
                found_vars = dict(css_property_pattern.findall(content))
                code_css_vars[code_path] = {k: v.strip() for k, v in found_vars.items()}
        elif os.path.isdir(abs_code_path):
            for root, _, files in os.walk(abs_code_path):
                for fname in files:
                    if fname.endswith((".css", ".scss", ".less", ".html", ".jsx", ".tsx")):
                        full_f = os.path.join(root, fname)
                        rel_f = os.path.relpath(full_f, base_dir)
                        with open(full_f, "r", encoding="utf-8") as f:
                            content = f.read()
                            found_vars = dict(css_property_pattern.findall(content))
                            code_css_vars[rel_f] = {k: v.strip() for k, v in found_vars.items()}

    # Audit token mapping against parsed CSS custom properties
    all_declared_vars = {}
    for fpath, vars_dict in code_css_vars.items():
        all_declared_vars.update(vars_dict)

    effective_tree = {"tokens": effective.tokens, "visual_language": effective.visual_language}
    for token_path, css_var in implementation.mappings.items():
        found_token, expected_val = _get_nested_value(effective_tree, token_path)
        if not found_token:
            findings.append(
                AuditFinding(
                    type="mechanical",
                    code="UNRESOLVED_TOKEN_MAPPING",
                    path=os.path.join(design_dir, "implementation.json"),
                    mapping=f"{token_path} -> {css_var}",
                    expected="Valid token in effective DNA",
                    actual="Token path not found",
                    message=f"Mapped token path '{token_path}' does not exist in effective DNA.",
                )
            )
            continue

        if css_var not in all_declared_vars:
            findings.append(
                AuditFinding(
                    type="mechanical",
                    code="MISSING_CSS_VARIABLE",
                    path="code_paths",
                    mapping=f"{token_path} -> {css_var}",
                    expected=expected_val,
                    actual="Not declared in CSS",
                    message=f"CSS property '{css_var}' mapped from '{token_path}' is missing in implementation code.",
                )
            )
        else:
            actual_css_val = all_declared_vars[css_var]
            if str(expected_val).lower() != str(actual_css_val).lower():
                findings.append(
                    AuditFinding(
                        type="mechanical",
                        code="CSS_PROPERTY_MISMATCH",
                        path="code_paths",
                        mapping=f"{token_path} -> {css_var}",
                        expected=str(expected_val),
                        actual=str(actual_css_val),
                        message=f"CSS variable '{css_var}' value '{actual_css_val}' does not match effective DNA token '{expected_val}'.",
                    )
                )

    # Step 4: Judgment findings — detect unmapped custom properties or non-approved overrides
    mapped_vars_set = set(implementation.mappings.values())
    for var_name, var_val in all_declared_vars.items():
        if var_name not in mapped_vars_set and ("color" in var_name or "radius" in var_name or "font" in var_name):
            findings.append(
                AuditFinding(
                    type="judgment",
                    code="UNMAPPED_DESIGN_VARIABLE",
                    path="code_paths",
                    mapping=None,
                    expected="Mapped token variable",
                    actual=f"{var_name}: {var_val}",
                    message=f"Unmapped styling variable '{var_name}' found in implementation code without explicit DNA mapping.",
                )
            )

    # Step 5: Needs-review findings — unlinked feedback events and pending proposals
    proposed_feedback_ids = {r.feedback_id for r in decisions if r.feedback_id}
    for fb in feedback_events:
        if fb.id not in proposed_feedback_ids:
            findings.append(
                AuditFinding(
                    type="needs-review",
                    code="UNACTIONED_FEEDBACK_EVENT",
                    path=os.path.join(design_dir, "feedback-events.jsonl"),
                    mapping=None,
                    expected="Associated decision proposal",
                    actual=fb.id,
                    message=f"Feedback event '{fb.id}' ('{fb.feedback}') has no associated decision proposal.",
                )
            )

    pending_proposals = [r for r in decision_map.values() if r.status == "proposed"]
    for prop in pending_proposals:
        findings.append(
            AuditFinding(
                type="needs-review",
                code="PENDING_DECISION_PROPOSAL",
                path=os.path.join(design_dir, "decisions.jsonl"),
                mapping=None,
                expected="Reviewed and approved/rejected",
                actual=prop.id,
                message=f"Decision proposal '{prop.id}' (scope: {prop.scope}) is pending review.",
            )
        )

    # Categorize summary count
    mechanical_count = sum(1 for f in findings if f.type == "mechanical")
    judgment_count = sum(1 for f in findings if f.type == "judgment")
    needs_review_count = sum(1 for f in findings if f.type == "needs-review")

    status: Literal["pass", "warning", "error"] = "pass"
    if findings:
        status = "warning"

    return AuditReport(
        status=status,
        summary={
            "total_findings": len(findings),
            "mechanical": mechanical_count,
            "judgment": judgment_count,
            "needs_review": needs_review_count,
        },
        findings=findings,
    )
