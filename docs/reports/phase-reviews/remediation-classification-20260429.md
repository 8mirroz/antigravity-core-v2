# Remediation Failure Classification (2026-04-29)

This document classifies the remaining 27 failures into actionable categories.

## 1. Classification Matrix

| Category | Count | Example Test | Diagnosis |
| :--- | :---: | :--- | :--- |
| **ENV_ERROR** | 5 | `test_routing` (baseline) | Fixture 'scenario' missing; script masquerading as test. |
| **TEST_DRIFT** | 10 | `test_doctor_warn_only_returns_ok` | Expects exit code 0; returns 2 due to missing (non-critical) API keys/Qwen. |
| **REAL_BUG** | 12 | `test_runtime_enriches_route_...` | `AgentRuntime.run` fails to update `agent_input.route_decision` with resolved metadata before provider execution. |

---

## 2. Detailed Breakdown

### 2.1 REAL_BUG: AgentRuntime Resolution Enrichment
- **Affected**: `tests/test_agent_runtime_dispatch.py`, `tests/test_swarmctl_trace_coverage.py` (partially).
- **Symptom**: `KeyError` on `orchestration_path`, `command_decision_reason`, etc.
- **Root Cause**: `AgentRuntime.run` computes `resolution` but never injects it back into `agent_input.route_decision`. Provider receives the raw input.
- **Risk**: Medium (Core routing works, but downstream tools/telemetry miss metadata).

### 2.2 REAL_BUG: Telemetry Contract Sync
- **Affected**: `tests/test_zera_hybrid_pilot_runtime_telemetry.py`
- **Symptom**: `KeyError: 'telemetry_schema'`
- **Root Cause**: Implementation of `ZeraCommandOS` or `contracts.py` out of sync with new telemetry schema.

### 2.3 TEST_DRIFT: Swarmctl Doctor Sensitivity
- **Affected**: `tests/test_swarmctl_doctor.py`
- **Symptom**: `AssertionError: 2 != 0`
- **Root Cause**: Doctor is returning "Critical" for missing optional dependencies (Qwen, API Keys) which were previously "Warnings".
- **Remediation**: Adjust `swarmctl.py` to treat missing optional components as `WARNING` (1) instead of `ERROR` (2), or update tests to accept status codes 0-1.

---

## 3. Recommended Fix Order
1. **Fix REAL_BUG (Runtime Enrichment)**: Restores core contract consistency.
2. **Fix TEST_DRIFT (Doctor)**: Clears noise from diagnostics.
3. **Fix ENV_ERROR (Baseline Fixture)**: Fixes integration suite collection.
