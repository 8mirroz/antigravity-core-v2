"""Canonical Pattern Intelligence Contracts (V1)."""

from __future__ import annotations

import hashlib
import json
import time
from dataclasses import asdict, dataclass, field
from enum import Enum
from typing import Any


class PatternKind(str, Enum):
    PROMPT_FRAGMENT = "prompt_fragment"
    SKILL = "skill"
    WORKFLOW = "workflow"
    TOOL_RECIPE = "tool_recipe"
    GUARDRAIL = "guardrail"
    VERIFICATION_RECIPE = "verification_recipe"
    OUTPUT_SCHEMA = "output_schema"
    ERROR_RECOVERY = "error_recovery"
    PROJECT_BOOTSTRAP_PATTERN = "project_bootstrap_pattern"
    DESIGN_PROFILE = "design_profile"
    UI_COMPONENT = "ui_component"


class ActivationMode(str, Enum):
    SUGGEST = "suggest"
    COMPOSE = "compose"
    BIND = "bind"
    ENFORCE = "enforce"


class TrustTier(str, Enum):
    TIER_A = "tier_a"  # Internal / Verified
    TIER_B = "tier_b"  # Allowlisted OSS
    TIER_C = "tier_c"  # External / Untrusted


class LifecycleState(str, Enum):
    QUARANTINED = "quarantined"
    CANDIDATE = "candidate"
    SHADOW = "shadow"
    APPROVED = "approved"
    DEPRECATED = "deprecated"
    REVOKED = "revoked"


@dataclass
class PatternSourceV1:
    provenance: str
    uri_repository: str
    commit: str
    content_hash: str
    license: str
    trust_tier: str = TrustTier.TIER_B.value
    update_policy: str = "manual_approval"
    imported_at: float = field(default_factory=time.time)

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> PatternSourceV1:
        return cls(**{k: v for k, v in data.items() if k in cls.__dataclass_fields__})


@dataclass
class PatternManifestV1:
    id: str
    version: str
    kind: str
    name: str
    summary: str
    description: str = ""
    applicability: dict[str, Any] = field(default_factory=dict)  # intents, roles, complexity, stacks, stages, error_signatures
    activation_mode: str = ActivationMode.SUGGEST.value
    payload_reference: str = ""  # path or raw content
    content_slots: dict[str, str] = field(default_factory=dict)  # role, strategy, constraints, examples, verification, output_schema
    token_cost: int = 100
    dependencies: list[str] = field(default_factory=list)
    negative_triggers: list[str] = field(default_factory=list)
    requested_capabilities: list[str] = field(default_factory=list)
    risks: list[str] = field(default_factory=list)
    verification_method: str = ""
    source: PatternSourceV1 | None = None
    state: str = LifecycleState.CANDIDATE.value
    immutable_digest: str = ""
    quality_score_prior: float = 0.5
    created_at: float = field(default_factory=time.time)

    def __post_init__(self):
        if not self.immutable_digest:
            self.immutable_digest = self.compute_digest()

    def compute_digest(self) -> str:
        """Compute SHA-256 digest of key manifest payload properties."""
        payload = {
            "id": self.id,
            "version": self.version,
            "kind": self.kind,
            "slots": self.content_slots,
            "payload_ref": self.payload_reference,
            "capabilities": sorted(self.requested_capabilities),
            "dependencies": sorted(self.dependencies),
        }
        serialized = json.dumps(payload, sort_keys=True)
        return hashlib.sha256(serialized.encode("utf-8")).hexdigest()

    def to_dict(self) -> dict[str, Any]:
        data = asdict(self)
        if self.source:
            data["source"] = self.source.to_dict()
        return data

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> PatternManifestV1:
        d = dict(data)
        if "source" in d and isinstance(d["source"], dict):
            d["source"] = PatternSourceV1.from_dict(d["source"])
        valid_keys = {f for f in cls.__dataclass_fields__}
        return cls(**{k: v for k, v in d.items() if k in valid_keys})


@dataclass
class PatternLockV1:
    version: str = "1.0"
    policy_index_digest: str = ""
    locked_patterns: dict[str, dict[str, Any]] = field(default_factory=dict)  # pattern_id -> {version, digest, kind, state}
    project_overrides: dict[str, dict[str, Any]] = field(default_factory=dict)  # pattern_id -> {enabled, thresholds, variant, local_triggers}
    created_at: float = field(default_factory=time.time)
    updated_at: float = field(default_factory=time.time)

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> PatternLockV1:
        valid_keys = {f for f in cls.__dataclass_fields__}
        return cls(**{k: v for k, v in data.items() if k in valid_keys})


@dataclass
class PatternOutcomeV1:
    activation_id: str
    task_id: str
    selection_id: str
    activated_digests: list[str]
    activation_reasons: list[str]
    verification_result: str = "passed"  # passed, failed, skipped
    token_cost_delta: int = 0
    latency_delta_ms: float = 0.0
    user_override: bool = False
    rollback_triggered: bool = False
    anonymized_quality_signals: dict[str, Any] = field(default_factory=dict)
    timestamp: float = field(default_factory=time.time)

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> PatternOutcomeV1:
        valid_keys = {f for f in cls.__dataclass_fields__}
        return cls(**{k: v for k, v in data.items() if k in valid_keys})


@dataclass
class TaskPatternContext:
    intent: str
    role: str = "engineer"
    complexity: str = "C2"  # C1..C5
    routing_vector: dict[str, Any] = field(default_factory=dict)
    project_type: str = "general"
    stack: list[str] = field(default_factory=list)
    current_workflow_stage: str = "planning"
    error_signatures: list[str] = field(default_factory=list)
    available_capabilities: list[str] = field(default_factory=list)
    project_lock: PatternLockV1 | None = None
    known_pattern_match: float = 0.0
    is_external_integration: bool = False
    is_repeated_error: bool = False
    explicit_user_request: str = ""

    def to_dict(self) -> dict[str, Any]:
        data = asdict(self)
        if self.project_lock:
            data["project_lock"] = self.project_lock.to_dict()
        return data

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> TaskPatternContext:
        d = dict(data)
        if "project_lock" in d and isinstance(d["project_lock"], dict):
            d["project_lock"] = PatternLockV1.from_dict(d["project_lock"])
        valid_keys = {f for f in cls.__dataclass_fields__}
        return cls(**{k: v for k, v in d.items() if k in valid_keys})


@dataclass
class ScoreBreakdown:
    pattern_id: str
    total_score: float
    relevance_score: float
    trigger_score: float
    stack_score: float
    quality_score: float
    trust_score: float
    freshness_score: float
    cost_score: float
    diversity_score: float
    penalties: float
    decision_reason: str


@dataclass
class PatternActivationBundle:
    selection_id: str
    primary: PatternManifestV1 | None = None
    alternate: PatternManifestV1 | None = None
    fallback: PatternManifestV1 | None = None
    score_breakdowns: list[ScoreBreakdown] = field(default_factory=list)
    effective_overrides: dict[str, Any] = field(default_factory=dict)
    applied_layers: list[str] = field(default_factory=list)
    pattern_status: str = "active"  # active, degraded, no_pattern_match

    def to_dict(self) -> dict[str, Any]:
        return {
            "selection_id": self.selection_id,
            "primary": self.primary.to_dict() if self.primary else None,
            "alternate": self.alternate.to_dict() if self.alternate else None,
            "fallback": self.fallback.to_dict() if self.fallback else None,
            "score_breakdowns": [asdict(s) for s in self.score_breakdowns],
            "effective_overrides": self.effective_overrides,
            "applied_layers": self.applied_layers,
            "pattern_status": self.pattern_status,
        }


@dataclass
class ContextPatch:
    slots: dict[str, str] = field(default_factory=dict)  # role, strategy, constraints, examples, verification, output_schema
    token_count: int = 0
    activated_patterns: list[str] = field(default_factory=list)
    status: str = "active"

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)
