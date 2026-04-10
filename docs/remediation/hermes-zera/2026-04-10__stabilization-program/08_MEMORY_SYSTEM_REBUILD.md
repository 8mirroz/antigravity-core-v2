# 08 Memory System Rebuild

## Objective
Materialize layered memory as a real runtime system.

## Status: NOT ADDRESSED IN STABILIZATION SPRINT

Memory system rebuild requires architectural changes beyond the scope of truth-layer fixes.

## Current State

### Memory Policy Layer
- **Exists:** `repos/packages/agent-os/src/agent_os/memory_policy_layer.py`
- **Called by runtime:** No
- **Imported by agent_runtime.py:** No
- **Status:** Dead code from runtime perspective

### Profile Injection
- `ProfileManager.get_summary_context()` reads `configs/orchestrator/user_profile.json`
- Result is blindly string-concatenated to the user's objective
- No `MemoryPolicyLayer` gate, no schema validation, no staleness check

### Actual Memory Distribution
- ~93% `general` classification
- ~91% `session_only` promotion state
- ~7% scope-tagged entries
- Declared layers (8) vs active layers (1): massive gap

### Retrieval
- Engine declared: `hybrid` (BM25 + LightRAG)
- Engine active: BM25 only
- No LightRAG retrieval events in traces
- No precision/recall tracking

## Documented In
- `artifacts/memory_layer_metrics.json` — full diagnostic

## Gaps
1. MemoryPolicyLayer not integrated into runtime
2. Profile injection bypasses all policy gates
3. No context budget management
4. Hybrid retrieval not active (BM25 only)
5. No retrieval precision/recall tracking
6. No memory contamination checks

## Recommended Actions
1. Integrate `MemoryPolicyLayer` into `agent_runtime.run()`
2. Scope profile injection with session boundaries
3. Add context budget tracker
4. Activate LightRAG retrieval or remove declaration
5. Add retrieval quality events to telemetry

## Exit Criteria
- ❌ Layered memory not visible in runtime artifacts
- ❌ General/session_only dominance not reduced
- ❌ Retrieval discipline not measurably improved
