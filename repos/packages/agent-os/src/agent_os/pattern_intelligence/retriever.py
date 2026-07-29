"""Hybrid Retriever for Pattern Intelligence."""

from __future__ import annotations

import json
import math
import re
import uuid
from typing import Any

from agent_os.pattern_intelligence.contracts import (
    LifecycleState,
    PatternActivationBundle,
    PatternManifestV1,
    ScoreBreakdown,
    TaskPatternContext,
)
from agent_os.pattern_intelligence.ranker import PatternRanker
from agent_os.pattern_intelligence.registry import PatternRegistry


class PatternRetriever:
    """Hybrid Search, Filtering, and Ranking engine for pattern selection."""

    def __init__(self, registry: PatternRegistry):
        self.registry = registry

    def resolve(self, context: TaskPatternContext) -> PatternActivationBundle:
        """Resolve suitable patterns for TaskPatternContext and build PatternActivationBundle."""
        selection_id = f"sel-{uuid.uuid4().hex[:12]}"

        # Preflight check: check if task needs deep retrieval vs exact preflight only
        deep_retrieval_needed = (
            context.complexity in ["C2", "C3", "C4", "C5"]
            or context.is_repeated_error
            or context.is_external_integration
            or context.known_pattern_match < 0.5
            or bool(context.explicit_user_request)
        )

        candidates = self._fetch_candidates(context, deep_retrieval=deep_retrieval_needed)

        # Apply Hard Filters
        filtered = self._apply_hard_filters(candidates, context)

        if not filtered:
            return PatternActivationBundle(
                selection_id=selection_id,
                primary=None,
                alternate=None,
                fallback=None,
                score_breakdowns=[],
                effective_overrides={},
                applied_layers=self._get_applied_layers(context),
                pattern_status="no_pattern_match",
            )

        # Rank Candidates
        scored_candidates: list[tuple[PatternManifestV1, ScoreBreakdown]] = []
        for manifest in filtered:
            bm25_score = self._bm25_match(manifest, context)
            sem_score = self._semantic_match(manifest, context)
            breakdown = PatternRanker.score_manifest(
                manifest=manifest,
                context=context,
                bm25_score=bm25_score,
                semantic_score=sem_score,
            )

            # Minimum score threshold
            if breakdown.total_score >= 0.35:
                scored_candidates.append((manifest, breakdown))

        # Sort descending by total_score
        scored_candidates.sort(key=lambda x: x[1].total_score, reverse=True)

        if not scored_candidates:
            return PatternActivationBundle(
                selection_id=selection_id,
                primary=None,
                alternate=None,
                fallback=None,
                score_breakdowns=[],
                effective_overrides={},
                applied_layers=self._get_applied_layers(context),
                pattern_status="no_pattern_match",
            )

        # Pick top 3 (primary, alternate, fallback)
        primary = scored_candidates[0][0] if len(scored_candidates) > 0 else None
        alternate = scored_candidates[1][0] if len(scored_candidates) > 1 else None
        fallback = scored_candidates[2][0] if len(scored_candidates) > 2 else None

        breakdowns = [s[1] for s in scored_candidates[:3]]

        return PatternActivationBundle(
            selection_id=selection_id,
            primary=primary,
            alternate=alternate,
            fallback=fallback,
            score_breakdowns=breakdowns,
            effective_overrides=context.project_lock.project_overrides if context.project_lock else {},
            applied_layers=self._get_applied_layers(context),
            pattern_status="active",
        )

    def explain(self, bundle: PatternActivationBundle) -> dict[str, Any]:
        """Explain selection choices and score breakdowns in detail."""
        return {
            "selection_id": bundle.selection_id,
            "pattern_status": bundle.pattern_status,
            "applied_layers": bundle.applied_layers,
            "primary": bundle.primary.id if bundle.primary else None,
            "breakdowns": [
                {
                    "pattern_id": b.pattern_id,
                    "total_score": b.total_score,
                    "reason": b.decision_reason,
                    "relevance": b.relevance_score,
                    "trust": b.trust_score,
                }
                for b in bundle.score_breakdowns
            ],
        }

    def _fetch_candidates(self, context: TaskPatternContext, deep_retrieval: bool) -> list[PatternManifestV1]:
        all_manifests = self.registry.list_patterns()

        # Step 1: Check Project Lock exact triggers first
        locked_ids = set()
        if context.project_lock:
            locked_ids = set(context.project_lock.locked_patterns.keys())

        candidates = []
        for manifest in all_manifests:
            # Always include project lock items or approved/shadow items
            if manifest.id in locked_ids or manifest.state in [LifecycleState.APPROVED.value, LifecycleState.SHADOW.value]:
                candidates.append(manifest)

        return candidates

    def _apply_hard_filters(self, candidates: list[PatternManifestV1], context: TaskPatternContext) -> list[PatternManifestV1]:
        filtered = []
        locked_overrides = context.project_lock.project_overrides if context.project_lock else {}

        for manifest in candidates:
            # 1. State Filter: Never activate revoked or quarantined
            if manifest.state in [LifecycleState.REVOKED.value, LifecycleState.QUARANTINED.value]:
                continue

            # 2. Project Override Disable check
            override = locked_overrides.get(manifest.id, {})
            if override.get("enabled") is False:
                continue

            # 3. Negative Triggers Filter
            if self._has_negative_trigger(manifest, context):
                continue

            # 4. Capability Filter: check if required capabilities exceed available
            missing = set(manifest.requested_capabilities) - set(context.available_capabilities)
            # If missing capabilities and not explicitly approved by user/project, filter out
            if missing and manifest.state != LifecycleState.APPROVED.value:
                continue

            filtered.append(manifest)

        return filtered

    def _has_negative_trigger(self, manifest: PatternManifestV1, context: TaskPatternContext) -> bool:
        for neg in manifest.negative_triggers:
            if context.intent and neg in context.intent.lower():
                return True
            if context.explicit_user_request and neg in context.explicit_user_request.lower():
                return True
        return False

    def _bm25_match(self, manifest: PatternManifestV1, context: TaskPatternContext) -> float:
        """Simple deterministic BM25 / term frequency match."""
        query_terms = set(re.findall(r"\w+", (context.intent + " " + context.explicit_user_request).lower()))
        if not query_terms:
            return 0.5

        target_text = (manifest.name + " " + manifest.summary + " " + json.dumps(manifest.applicability)).lower()
        target_terms = re.findall(r"\w+", target_text)
        if not target_terms:
            return 0.1

        match_count = sum(1 for term in query_terms if term in target_terms)
        score = match_count / len(query_terms)
        return min(1.0, score + 0.2)

    def _semantic_match(self, manifest: PatternManifestV1, context: TaskPatternContext) -> float:
        """Deterministic TF-IDF keyword vector similarity match."""
        try:
            query = f"{context.intent} {context.role} {' '.join(context.stack)}"
            target = f"{manifest.name} {manifest.summary} {manifest.kind}"

            q_words = set(query.lower().split())
            t_words = set(target.lower().split())

            if not q_words or not t_words:
                return 0.3

            intersection = q_words.intersection(t_words)
            similarity = len(intersection) / math.sqrt(len(q_words) * len(t_words))
            return min(1.0, similarity * 1.5)
        except Exception:
            # Deterministic fallback
            return self._bm25_match(manifest, context)

    def _get_applied_layers(self, context: TaskPatternContext) -> list[str]:
        layers = ["1.SystemSafety", "2.GlobalGuardrails"]
        if context.project_lock:
            layers.append("3.ProjectLock")
        layers.extend(["4.DomainPack", "5.GlobalApprovedRegistry", "6.SessionSuggestions"])
        return layers
