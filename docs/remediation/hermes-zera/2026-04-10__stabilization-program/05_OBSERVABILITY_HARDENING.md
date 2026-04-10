# 05 — Observability Hardening

**Date:** 2026-04-10
**Scope:** Trace schema, event taxonomy, lifecycle semantics
**Status:** Complete

## Changes Made

### Trace Schema v2.1

The observability trace schema was updated from v2.0 to v2.1 with **9 new event types** added to the canonical registry. All previously unregistered events that were being emitted by runtime components are now formally declared in the schema.

### New Event Types

| Event | Category | Status |
|-------|----------|--------|
| `runtime_provider_selected` | lifecycle | Registered |
| `runtime_provider_executed` | lifecycle | Registered |
| `runtime_provider_completed` | lifecycle | **New** |
| `runtime_provider_failed` | lifecycle | Registered |
| `runtime_fallback_invoked` | reliability | Registered |
| `runtime_catalog_preflight` | discovery | Registered |
| `memory_policy_violation` | enforcement | Registered |
| `tool_validation_failed` | governance | Registered |
| `registry_workflow_missing` | routing | Registered (not yet emitting) |

### Lifecycle Semantics

The provider lifecycle now follows a strict three-state progression:

```
selected → executed → completed_unverified
```

- **`selected`** — Provider chosen by router/model-alias resolution
- **`executed`** — Provider invocation began (does not imply success)
- **`completed_unverified`** — Provider returned output; quality not yet asserted

The new `runtime_provider_completed` event replaces the previous ambiguous `runtime_success` which conflated selection, execution, and completion into a single signal.

### Previously Unregistered Events

All events that were being emitted by Hermes runtime components but not declared in the schema are now registered. This eliminates the "silent event" gap where trace consumers could not distinguish between "event does not exist" and "event is not in schema."

### Verification

```bash
# Validate schema completeness
python3 -c "from repos.packages.agent_os.observability import schema; print(schema.v2_1.event_count)"
```

## Open Items

- `registry_workflow_missing` is registered in the schema but not yet emitting from the router. Tracked separately.
- Event severity levels not yet formalized (all events currently at INFO).
