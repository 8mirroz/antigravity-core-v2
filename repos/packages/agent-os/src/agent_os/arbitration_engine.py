from __future__ import annotations

import logging
import re
from pathlib import Path
from typing import Any, Dict

from .config_loader import ModularConfigLoader

logger = logging.getLogger(__name__)

class ArbitrationEngine:
    """Orchestrates lane selection based on complex arbitration rules."""

    def __init__(self, repo_root: Path) -> None:
        self.repo_root = repo_root
        self.config_loader = ModularConfigLoader(str(repo_root))
        self._rules = self.config_loader.get("routing_arbitration_rules")
        self._intent_catalog = self.config_loader.get("routing_intent_catalog")

    def resolve_decision(self, intent_profile: Dict[str, Any], context: Dict[str, Any]) -> Dict[str, Any]:
        """Calculates the target lane and selection reason."""
        merged_context = {**intent_profile, **context}
        intent_class = str(merged_context.get("intent_class") or "").strip()
        default_lane = self._default_lane(intent_class, intent_profile)
        escalation_path = self._lane_escalation_path(default_lane)
        decision = {
            "lane": default_lane,
            "reason": f"default_{default_lane}_lane",
            "escalation_path": escalation_path
        }

        # 1. Apply structured arbitration rules first.
        for rule in self._iter_rules():
            condition = str(rule.get("condition") or rule.get("when") or "").strip()
            if not condition:
                continue
            if self._evaluate_condition(condition, merged_context):
                lane = str(rule.get("lane") or rule.get("action") or default_lane).strip()
                lane = self._normalize_lane(lane, default_lane)
                decision["lane"] = lane
                decision["reason"] = f"rule_{rule.get('id') or rule.get('name') or 'unnamed'}"
                decision["escalation_path"] = self._rule_escalation_path(rule, lane)
                return decision

        # 2. Fall back to a conservative heuristic when no rule matches.
        inferred_lane = self._infer_lane(merged_context, default_lane)
        decision["lane"] = inferred_lane
        decision["reason"] = (
            f"default_{default_lane}_lane" if inferred_lane == default_lane else f"inferred_{inferred_lane}_lane"
        )
        decision["escalation_path"] = self._lane_escalation_path(inferred_lane)
        return decision

    def _default_lane(self, intent_class: str, intent_profile: Dict[str, Any]) -> str:
        profile_lane = self._routing_profile(intent_class).get("default_lane")
        candidate = profile_lane or intent_profile.get("default_lane") or "quality"
        return self._normalize_lane(str(candidate), "quality")

    def _routing_profile(self, intent_class: str) -> Dict[str, Any]:
        routing_profiles = self._intent_catalog.get("routing_profiles", {})
        if not isinstance(routing_profiles, dict):
            return {}
        profile = routing_profiles.get(intent_class, {})
        return profile if isinstance(profile, dict) else {}

    def _iter_rules(self) -> list[dict[str, Any]]:
        arbitration_logic = self._rules.get("arbitration_logic", {})
        structured_rules = arbitration_logic.get("rules", []) if isinstance(arbitration_logic, dict) else []
        if isinstance(structured_rules, list) and structured_rules:
            return [rule for rule in structured_rules if isinstance(rule, dict)]

        overrides = self._rules.get("overrides", [])
        if isinstance(overrides, list) and overrides:
            return [rule for rule in overrides if isinstance(rule, dict)]

        legacy_rules = self._rules.get("rules", [])
        if isinstance(legacy_rules, list):
            return [rule for rule in legacy_rules if isinstance(rule, dict)]
        return []

    def _normalize_lane(self, lane: str, fallback: str) -> str:
        normalized = lane.strip().lower()
        if normalized in {"fast", "quality", "swarm"}:
            return normalized
        return fallback

    def _lane_escalation_path(self, lane: str) -> list[str]:
        escalation_path = self._rules.get("escalation_path", {})
        if isinstance(escalation_path, dict):
            path = escalation_path.get(lane, [])
            if isinstance(path, list) and path:
                return [str(item) for item in path if str(item).strip()]
        if lane == "fast":
            return ["fast", "quality", "swarm"]
        if lane == "quality":
            return ["quality", "swarm"]
        return ["swarm"]

    def _rule_escalation_path(self, rule: Dict[str, Any], lane: str) -> list[str]:
        path = rule.get("escalation_path")
        if isinstance(path, list) and path:
            return [str(item) for item in path if str(item).strip()]
        return self._lane_escalation_path(lane)

    def _infer_lane(self, context: Dict[str, Any], default_lane: str) -> str:
        blast_radius = float(context.get("blast_radius", 0.0) or 0.0)
        uncertainty = float(context.get("uncertainty", 0.0) or 0.0)
        external_dependency_risk = float(context.get("external_dependency_risk", 0.0) or 0.0)
        ambiguity = float(context.get("ambiguity", 0.0) or 0.0)
        task_complexity = float(context.get("task_complexity", 0.0) or 0.0)
        novelty = float(context.get("novelty", 0.0) or 0.0)
        reversibility = float(context.get("reversibility", 0.0) or 0.0)
        known_pattern_match = float(context.get("known_pattern_match", 1.0) or 1.0)

        if blast_radius > 0.7 or uncertainty > 0.6 or external_dependency_risk > 0.5:
            return "swarm"
        if ambiguity > 0.4 or task_complexity > 0.4 or novelty > 0.4:
            return "quality"
        if reversibility < 0.2 and task_complexity < 0.3 and uncertainty < 0.25 and known_pattern_match > 0.7:
            return "fast"
        return default_lane

    def _evaluate_condition(self, condition: str, context: Dict[str, Any]) -> bool:
        """Evaluates a rule condition against the current context.
        Supports:
        - Numeric comparisons: key > value, key == value
        - List containment: task_tags contains [tag]
        - Boolean logic: AND, OR
        """
        try:
            def eval_clause(clause: str) -> bool:
                clause = clause.strip()
                
                # Case: task_tags contains [tag]
                if " contains " in clause:
                    key, val = clause.split(" contains ")
                    key = key.strip()
                    val = val.strip().strip("[]").strip("'\"")
                    haystack = context.get(key, [])
                    if isinstance(haystack, str): # Fallback for single string tags
                        haystack = [haystack]
                    return val in haystack

                # Case: Numeric comparisons
                match = re.search(r"(\w+)\s*([<>=!]+)\s*([\d\.]+|true|false|'[^']+'|\"[^\"]+\")", clause)
                if not match:
                    # Check for simple boolean flags
                    if clause in context:
                        return bool(context[clause])
                    return False
                
                key, op, val = match.groups()
                
                # Context key resolution (e.g., ambiguity_score -> ambiguity)
                ctx_key = key
                if key not in context and key.endswith("_score"):
                    candidate = key[:-6]
                    if candidate in context:
                        ctx_key = candidate
                
                left_val = context.get(ctx_key)
                if left_val is None:
                    return False

                # Handle numeric vs string/bool
                if val.lower() == "true": right_val = True
                elif val.lower() == "false": right_val = False
                elif val.startswith(("'","\"")): right_val = val.strip("'\"")
                else: 
                    try:
                        right_val = float(val)
                        left_val = float(left_val)
                    except (ValueError, TypeError):
                        right_val = val
                
                if op == ">": return left_val > right_val
                if op == "<": return left_val < right_val
                if op == ">=": return left_val >= right_val
                if op == "<=": return left_val <= right_val
                if op == "==": return left_val == right_val
                if op == "!=": return left_val != right_val
                return False

            if " OR " in condition:
                return any(eval_clause(c) for c in condition.split(" OR "))
            if " AND " in condition:
                return all(eval_clause(c) for c in condition.split(" AND "))
            
            return eval_clause(condition)

        except Exception as exc:
            logger.error("Failed to evaluate arbitration condition '%s': %s", condition, exc)
            return False
