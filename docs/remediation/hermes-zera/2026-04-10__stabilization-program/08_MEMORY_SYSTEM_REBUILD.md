# 08 — Memory System Rebuild

**Date:** 2026-04-10
**Scope:** MemoryPolicyLayer, profile injection, classification accuracy
**Status:** NOT addressed in stabilization sprint

## Assessment

The memory system was scoped for the stabilization program but received no implementation work. The issues are architectural and require a dedicated effort.

### MemoryPolicyLayer — Exists but Not Called

`MemoryPolicyLayer` is implemented in the codebase but is **never invoked** in the active request path. The layer exists as dead code — defined, importable, but not wired into the retrieval pipeline.

**Root cause:** Profile injection bypasses the policy layer entirely, writing directly to the BM25 index without policy validation.

### Profile Injection Bypass

The current profile injection path:

```
Profile data → BM25 index (direct)
```

Should be:

```
Profile data → MemoryPolicyLayer → BM25 index (validated)
```

The bypass means:
- No policy-based filtering on injected profiles
- No classification validation at write time
- No enforcement of memory retention rules

### Classification Accuracy

**93% flat general classification.**

The BM25 classifier achieves 93% accuracy on general-purpose queries using lexical matching. This is acceptable but not excellent. The flat rate indicates:
- No improvement on specialized domains (telegram, MCP, routing)
- No adaptive learning — same accuracy for all query types
- Lexical-only matching misses semantic similarity

### Artifact

Full metrics documented in:
```
docs/remediation/hermes-zera/2026-04-10__stabilization-program/artifacts/memory_layer_metrics.json
```

## Why This Was Not Addressed

The memory system rebuild requires:
1. Wiring `MemoryPolicyLayer` into the retrieval pipeline
2. Fixing profile injection to route through the policy layer
3. Domain-specific classification improvements (beyond flat 93%)
4. Potential move from BM25 lexical to hybrid semantic retrieval

These are architectural changes that cannot be safely made within a stabilization sprint. They require dedicated design, testing, and rollout planning.

## Recommendation

Treat as a standalone epic. Minimum 2-3 days of focused work.
