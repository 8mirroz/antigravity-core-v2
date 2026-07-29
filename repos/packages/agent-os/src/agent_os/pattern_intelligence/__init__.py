"""Pattern Intelligence System for Agent OS.

Governed adaptive multi-layer prompt, skill, workflow, guardrail, and verification recipe intelligence system.
"""

from agent_os.pattern_intelligence.contracts import (
    PatternManifestV1,
    PatternSourceV1,
    PatternLockV1,
    PatternOutcomeV1,
    TaskPatternContext,
    PatternActivationBundle,
    ContextPatch,
    PatternKind,
    ActivationMode,
    TrustTier,
    LifecycleState,
)
from agent_os.pattern_intelligence.registry import PatternRegistry
from agent_os.pattern_intelligence.retriever import PatternRetriever
from agent_os.pattern_intelligence.compiler import PatternContextCompiler
from agent_os.pattern_intelligence.lock import PatternLockManager
from agent_os.pattern_intelligence.evaluator import ShadowEvaluator

__all__ = [
    "PatternManifestV1",
    "PatternSourceV1",
    "PatternLockV1",
    "PatternOutcomeV1",
    "TaskPatternContext",
    "PatternActivationBundle",
    "ContextPatch",
    "PatternKind",
    "ActivationMode",
    "TrustTier",
    "LifecycleState",
    "PatternRegistry",
    "PatternRetriever",
    "PatternContextCompiler",
    "PatternLockManager",
    "ShadowEvaluator",
]
