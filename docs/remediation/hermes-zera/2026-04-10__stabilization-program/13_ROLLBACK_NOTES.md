# Rollback Notes — Hermes + Zera Stabilization

**Date:** 2026-04-10
**Principle:** All fixes are reversible. None are recommended for rollback.

---

## Per-Fix Rollback Instructions

### FIX-001 to 004: Benchmark Identity (`analyze_benchmark.py`)
```bash
cd /Users/user/antigravity-core
git checkout HEAD -- configs/tooling/analyze_benchmark.py
```
**Impact of rollback:** Benchmark returns to inflated coverage with false pass rates.
**Recommendation:** DO NOT ROLLBACK.

### FIX-005: MCP Validator Exit Code (`test_mcp_profiles.py`)
```bash
cd /Users/user/antigravity-core
git checkout HEAD -- scripts/internal/test_mcp_profiles.py
```
**Impact of rollback:** Validator returns to always-exit-0 behavior (false-green).
**Recommendation:** DO NOT ROLLBACK.

### FIX-006 to 007: Runtime Lifecycle Events (`agent_runtime.py`)
```bash
cd /Users/user/antigravity-core
git checkout HEAD -- repos/packages/agent-os/src/agent_os/agent_runtime.py
```
**Impact of rollback:** Success-washing returns — `status=ok` on selection, no completion event.
**Recommendation:** DO NOT ROLLBACK.

### FIX-008 to 009: Honest Verification Status (`agent_os_python.py`)
```bash
cd /Users/user/antigravity-core
git checkout HEAD -- repos/packages/agent-os/src/agent_os/runtime_providers/agent_os_python.py
```
**Impact of rollback:** `verification_result` returns to `status=ok` with `verification_status=not-run`.
**Recommendation:** DO NOT ROLLBACK.

### FIX-010: Provider Parity Methods (`runtime_registry.py`)
```bash
cd /Users/user/antigravity-core
git checkout HEAD -- repos/packages/agent-os/src/agent_os/runtime_registry.py
```
**Impact of rollback:** `provider_parity_report()`, `is_registered()`, `is_available()` methods lost. Fallback chain returns to `is_enabled()` (allows unregistered providers).
**Recommendation:** DO NOT ROLLBACK.

### FIX-011: Disable Unregistered Providers (`runtime_providers.json`)
```bash
cd /Users/user/antigravity-core
git checkout HEAD -- configs/tooling/runtime_providers.json
```
**Impact of rollback:** `hermes` and `twentyfirst_agents` re-enabled but still unreachable (parity_ok: false).
**Recommendation:** DO NOT ROLLBACK. If providers are needed, create factories first.

### FIX-012: Trace Schema v2.1 (`trace_schema.json`)
```bash
cd /Users/user/antigravity-core
git checkout HEAD -- configs/tooling/trace_schema.json
```
**Impact of rollback:** 9 event types removed from schema, status values reduced.
**Recommendation:** DO NOT ROLLBACK.

---

## Bulk Rollback

To revert ALL changes from this stabilization program:

```bash
cd /Users/user/antigravity-core
git checkout HEAD -- \
  configs/tooling/analyze_benchmark.py \
  scripts/internal/test_mcp_profiles.py \
  repos/packages/agent-os/src/agent_os/agent_runtime.py \
  repos/packages/agent-os/src/agent_os/runtime_providers/agent_os_python.py \
  repos/packages/agent-os/src/agent_os/runtime_registry.py \
  configs/tooling/runtime_providers.json \
  configs/tooling/trace_schema.json
rm scripts/validation/check_workflow_integrity.py
rm scripts/validation/check_persona_enforcement.py
```

**Impact:** System returns to pre-stabilization state with all truth-layer failures restored.
**Recommendation:** NEVER DO THIS.

---

## Doctor Checks (New Files — No Rollback Needed)

These are new files and don't affect existing behavior:
- `scripts/validation/check_workflow_integrity.py` — safe to keep or remove
- `scripts/validation/check_persona_enforcement.py` — safe to keep or remove
