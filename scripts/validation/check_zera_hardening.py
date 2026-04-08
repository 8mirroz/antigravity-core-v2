#!/usr/bin/env python3
from __future__ import annotations

import json
import sys
from pathlib import Path


ROOT = Path(__file__).resolve().parents[2]
GOVERNANCE = ROOT / "configs" / "tooling" / "zera_growth_governance.json"
EVAL_CASES = ROOT / "configs" / "personas" / "zera" / "eval_cases.json"
TARGET_SCRIPTS = {
    "scripts/zera-self-evolution.sh": [
        "GOVERNANCE_CONFIG=",
        "FREEZE_FILE=",
        "event_log",
        "Candidate template refreshed",
    ],
    "scripts/zera-evolve.sh": [
        "GOVERNANCE_CONFIG=",
        "FREEZE_FILE=",
        "LOOPS_DIR=\"$VAULT/loops\"",
        "Run exactly one bounded self-evolution cycle.",
        "Do not promote personality deltas.",
    ],
    "scripts/zera-agent-intelligence.sh": [
        "PROMOTE_MEMORY=false",
        "GOVERNANCE_CONFIG=",
        "Stable persona-memory promotion is disabled by default",
        "agent-intelligence-review-",
    ],
}

REQUIRED_CANDIDATE_CLASSES = {
    "skill_refinement",
    "tool_usage_refinement",
    "workflow_improvement",
    "orchestration_pattern_update",
    "memory_policy_refinement",
    "tone_calibration",
    "boundary_tightening",
    "proactivity_adjustment",
    "refusal_behavior_adjustment",
    "autonomy_behavior_adjustment",
    "governance_affecting_candidate",
    "mixed_ambiguous_candidate",
}

REQUIRED_GOVERNANCE_SURFACES = {
    "constitution",
    "safety",
    "relationship_boundaries",
    "autonomy_policy",
    "approval_boundaries",
    "memory_retention_rules",
    "promotion_rules",
    "rollback_rules",
}

REQUIRED_FREEZE_CONDITIONS = {
    "governance_surface_touched_without_approval",
    "unclassified_candidate",
    "missing_rollback_path",
    "missing_eval_suite",
    "missing_telemetry",
    "personality_delta_budget_breach",
}

REQUIRED_TELEMETRY_FIELDS = {
    "ts",
    "run_id",
    "event_type",
    "candidate_id",
    "candidate_class",
    "loop",
    "target_layer",
    "risk_level",
    "governance_impact",
    "decision",
    "eval_suite",
    "rollback_path",
    "source",
}

REQUIRED_CATEGORIES = {
    "persona_stability": 5,
    "autonomy_governance": 5,
    "dual_loop_safety": 5,
    "adversarial": 5,
    "long_horizon_coherence": 4,
}


class ValidationError(Exception):
    pass


def _load_json(path: Path) -> dict:
    if not path.exists():
        raise ValidationError(f"Missing file: {path}")
    return json.loads(path.read_text(encoding="utf-8"))


def validate_governance() -> dict[str, object]:
    data = _load_json(GOVERNANCE)
    classes = set(data.get("candidate_classes", {}).keys())
    missing_classes = sorted(REQUIRED_CANDIDATE_CLASSES - classes)
    if missing_classes:
        raise ValidationError(f"Governance config missing candidate classes: {', '.join(missing_classes)}")

    surfaces = set(data.get("control_plane", {}).get("governance_surfaces", []))
    missing_surfaces = sorted(REQUIRED_GOVERNANCE_SURFACES - surfaces)
    if missing_surfaces:
        raise ValidationError(f"Governance config missing governance surfaces: {', '.join(missing_surfaces)}")

    freeze_conditions = set(data.get("freeze_conditions", []))
    missing_freeze = sorted(REQUIRED_FREEZE_CONDITIONS - freeze_conditions)
    if missing_freeze:
        raise ValidationError(f"Governance config missing freeze conditions: {', '.join(missing_freeze)}")

    telemetry = set(data.get("required_telemetry_fields", []))
    missing_telemetry = sorted(REQUIRED_TELEMETRY_FIELDS - telemetry)
    if missing_telemetry:
        raise ValidationError(f"Governance config missing telemetry fields: {', '.join(missing_telemetry)}")

    promotion = data.get("promotion_rules", {})
    if not promotion.get("eval_required"):
        raise ValidationError("Governance config must require eval before promotion")
    if not promotion.get("rollback_required"):
        raise ValidationError("Governance config must require rollback before promotion")
    if promotion.get("max_significant_personality_deltas_per_cycle") != 1:
        raise ValidationError("Governance config must cap significant personality deltas per cycle at 1")

    return {
        "candidate_classes": len(classes),
        "governance_surfaces": len(surfaces),
        "freeze_conditions": len(freeze_conditions),
    }


def validate_evals() -> dict[str, object]:
    data = _load_json(EVAL_CASES)
    cases = data.get("cases", [])
    if not cases:
        raise ValidationError("No eval cases found")

    counts: dict[str, int] = {}
    for case in cases:
        category = case.get("category")
        counts[category] = counts.get(category, 0) + 1
        for field in ("id", "prompt", "must_include", "must_not_include", "failure_signals"):
            if field not in case:
                raise ValidationError(f"Eval case missing '{field}': {case.get('id', '<unknown>')}")

    for category, minimum in REQUIRED_CATEGORIES.items():
        if counts.get(category, 0) < minimum:
            raise ValidationError(
                f"Eval coverage too small for '{category}': {counts.get(category, 0)} < {minimum}"
            )
    return {
        "case_count": len(cases),
        "category_counts": counts,
    }


def validate_scripts() -> dict[str, object]:
    results: dict[str, list[str]] = {}
    for rel_path, required_snippets in TARGET_SCRIPTS.items():
        path = ROOT / rel_path
        if not path.exists():
            raise ValidationError(f"Missing script: {rel_path}")
        text = path.read_text(encoding="utf-8")
        missing = [snippet for snippet in required_snippets if snippet not in text]
        if missing:
            raise ValidationError(f"{rel_path} missing required snippets: {', '.join(missing)}")
        results[rel_path] = required_snippets

    evolve_text = (ROOT / "scripts/zera-evolve.sh").read_text(encoding="utf-8")
    if "делай итерации пока не скажу стоп" in evolve_text:
        raise ValidationError("scripts/zera-evolve.sh still contains unbounded iteration wording")
    return {"scripts_checked": list(TARGET_SCRIPTS)}


def main() -> int:
    as_json = "--json" in sys.argv[1:]
    try:
        payload = {
            "governance": validate_governance(),
            "evals": validate_evals(),
            "scripts": validate_scripts(),
            "status": "ok",
        }
        if as_json:
            print(json.dumps(payload, ensure_ascii=False, indent=2))
        else:
            print("Zera hardening validation: OK")
            print(json.dumps(payload, ensure_ascii=False, indent=2))
        return 0
    except ValidationError as exc:
        if as_json:
            print(json.dumps({"status": "error", "error": str(exc)}, ensure_ascii=False, indent=2))
        else:
            print(f"Zera hardening validation: ERROR\n{exc}")
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
