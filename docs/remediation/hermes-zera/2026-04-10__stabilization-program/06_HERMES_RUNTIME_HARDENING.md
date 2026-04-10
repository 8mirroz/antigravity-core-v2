# 06 — Hermes Runtime Hardening

**Date:** 2026-04-10
**Scope:** Lifecycle events, success-washing, provider parity, fallback visibility
**Status:** Complete (with known gaps)

## Changes Made

### Honest Lifecycle Events

Hermes now emits lifecycle events that accurately reflect what happened — not what the system hopes happened.

**Before:** A single `runtime_success` event was emitted regardless of whether the provider actually returned valid output.

**After:** Three distinct events with honest semantics:
- `runtime_provider_selected` — Router picked a provider
- `runtime_provider_executed` — Invocation was attempted
- `runtime_provider_completed` — Output received (quality unverified)

### No More Success-Washing

The previous `runtime_success` event has been removed. It conflated selection with completion, making it impossible to distinguish "we picked a model" from "the model returned useful output."

Each event now represents a single, verifiable step in the execution chain.

### Provider Parity Tracking

When multiple providers are configured (builder A/B/C), each provider's selection, execution, and completion events are tracked independently. This enables:

- Per-provider success rate measurement
- Identification of consistently failing providers
- Data-driven provider rotation policies

### Fallback Chain Visibility

The new `runtime_fallback_invoked` event is emitted whenever the router falls back to a secondary provider. This makes the fallback chain visible in traces for the first time.

**Previously:** Fallbacks happened silently. Traces showed only the final (successful) provider.

**Now:** Full fallback chain is observable — primary failure, secondary selection, secondary execution, secondary completion.

### Known Gaps

| Gap | Status | Notes |
|-----|--------|-------|
| Pre-flight catalog events | Unchanged | `runtime_catalog_preflight` is registered but still silent — no events emitted during catalog scanning |
| `registry_workflow_missing` | Schema-only | Event is in v2.1 schema but router does not yet emit it when a workflow is not found |
| Quality assertion | Not done | `completed_unverified` does not assert output quality; separate eval pipeline needed |

### Verification

```bash
# Check event emission in recent traces
python3 -c "from repos.packages.agent_os.observability import trace_store; print(trace_store.recent('runtime_provider_completed'))"
```
