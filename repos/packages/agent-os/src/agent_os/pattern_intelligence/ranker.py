"""9-factor Weighted Ranker for Pattern Intelligence candidates."""

from __future__ import annotations

import math
import time
from typing import Any

from agent_os.pattern_intelligence.contracts import (
    PatternManifestV1,
    ScoreBreakdown,
    TaskPatternContext,
    TrustTier,
)


class PatternRanker:
    """Ranks pattern candidates against a TaskPatternContext using a 9-factor weighted formula."""

    # Weights
    W_SEMANTIC = 0.30
    W_INTENT = 0.20
    W_STACK = 0.15
    W_QUALITY = 0.15
    W_TRUST = 0.08
    W_FRESHNESS = 0.05
    W_COST = 0.05
    W_DIVERSITY = 0.02

    @staticmethod
    def score_manifest(
        manifest: PatternManifestV1,
        context: TaskPatternContext,
        bm25_score: float = 0.5,
        semantic_score: float = 0.5,
        already_selected: list[PatternManifestV1] | None = None,
    ) -> ScoreBreakdown:
        """Compute comprehensive 9-factor score breakdown for a single candidate pattern."""

        # 1. Semantic / Task relevance (0..1)
        relevance_score = min(1.0, max(0.0, (bm25_score + semantic_score) / 2.0))

        # 2. Intent & Trigger compatibility (0..1)
        trigger_score = PatternRanker._calc_trigger_score(manifest, context)

        # 3. Project / Stack compatibility (0..1)
        stack_score = PatternRanker._calc_stack_score(manifest, context)

        # 4. Quality gain (0..1)
        quality_score = min(1.0, max(0.0, manifest.quality_score_prior))

        # 5. Source trust (0..1)
        trust_score = 1.0
        if manifest.source:
            if manifest.source.trust_tier == TrustTier.TIER_A.value:
                trust_score = 1.0
            elif manifest.source.trust_tier == TrustTier.TIER_B.value:
                trust_score = 0.8
            else:
                trust_score = 0.4

        # 6. Freshness (0..1)
        freshness_score = PatternRanker._calc_freshness(manifest.created_at)

        # 7. Token / Cost efficiency (0..1)
        # Higher score for smaller token cost under budget
        cost_score = max(0.1, 1.0 - (manifest.token_cost / 2000.0))

        # 8. Diversity (0..1)
        diversity_score = 1.0
        if already_selected:
            kinds_selected = {p.kind for p in already_selected}
            if manifest.kind in kinds_selected:
                diversity_score = 0.5

        # 9. Penalties (0..1)
        penalties = PatternRanker._calc_penalties(manifest, context)

        raw_total = (
            PatternRanker.W_SEMANTIC * relevance_score
            + PatternRanker.W_INTENT * trigger_score
            + PatternRanker.W_STACK * stack_score
            + PatternRanker.W_QUALITY * quality_score
            + PatternRanker.W_TRUST * trust_score
            + PatternRanker.W_FRESHNESS * freshness_score
            + PatternRanker.W_COST * cost_score
            + PatternRanker.W_DIVERSITY * diversity_score
        )

        final_total = max(0.0, raw_total - penalties)

        reason = (
            f"Rel={relevance_score:.2f}, Trig={trigger_score:.2f}, Stack={stack_score:.2f}, "
            f"Qual={quality_score:.2f}, Trust={trust_score:.2f}, Pen={penalties:.2f}"
        )

        return ScoreBreakdown(
            pattern_id=manifest.id,
            total_score=round(final_total, 4),
            relevance_score=round(relevance_score, 4),
            trigger_score=round(trigger_score, 4),
            stack_score=round(stack_score, 4),
            quality_score=round(quality_score, 4),
            trust_score=round(trust_score, 4),
            freshness_score=round(freshness_score, 4),
            cost_score=round(cost_score, 4),
            diversity_score=round(diversity_score, 4),
            penalties=round(penalties, 4),
            decision_reason=reason,
        )

    @staticmethod
    def _calc_trigger_score(manifest: PatternManifestV1, context: TaskPatternContext) -> float:
        score = 0.3
        app = manifest.applicability or {}

        # Intent match
        intents = app.get("intents", [])
        if context.intent and any(i in context.intent.lower() for i in intents):
            score += 0.4

        # Error signature match
        error_sigs = app.get("error_signatures", [])
        if context.error_signatures and any(e in context.error_signatures for e in error_sigs):
            score += 0.3

        # Workflow stage match
        stages = app.get("workflow_stages", [])
        if context.current_workflow_stage and context.current_workflow_stage in stages:
            score += 0.2

        return min(1.0, score)

    @staticmethod
    def _calc_stack_score(manifest: PatternManifestV1, context: TaskPatternContext) -> float:
        app = manifest.applicability or {}
        req_stacks = app.get("stacks", [])

        if not req_stacks or "general" in req_stacks:
            return 0.8

        if not context.stack:
            return 0.5

        matches = set(req_stacks).intersection(set(context.stack))
        if matches:
            return 1.0
        return 0.2

    @staticmethod
    def _calc_freshness(created_at: float) -> float:
        if not created_at:
            return 0.5
        age_days = (time.time() - created_at) / 86400.0
        if age_days < 7:
            return 1.0
        elif age_days < 30:
            return 0.8
        elif age_days < 90:
            return 0.6
        return 0.4

    @staticmethod
    def _calc_penalties(manifest: PatternManifestV1, context: TaskPatternContext) -> float:
        penalty = 0.0

        # Check negative triggers
        for neg in manifest.negative_triggers:
            if (context.intent and neg in context.intent.lower()) or (context.explicit_user_request and neg in context.explicit_user_request.lower()):
                penalty += 0.5

        # Check missing capabilities
        missing_caps = set(manifest.requested_capabilities) - set(context.available_capabilities)
        if missing_caps:
            penalty += 0.3 * len(missing_caps)

        # Risk penalty
        if manifest.risks:
            penalty += 0.1 * len(manifest.risks)

        return min(1.0, penalty)
