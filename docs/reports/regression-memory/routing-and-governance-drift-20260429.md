# Routing and Governance Drift Memory (2026-04-29)

## 1. UnifiedRouter Priority Logic Defect
**Incident**: Router was prioritizing provider-level fallback models over role-specific models defined in `router.yaml`.
**Root Cause**: Incorrect iteration order in `UnifiedRouter.route()` and rejection of raw model IDs without the `$` prefix.
**Resolution**: 
- Updated `model_router.py` to support raw model IDs.
- Fixed prioritization to respect `router.yaml` role assignments (e.g., T1 should use `o3-mini` if assigned, not fall back to `gpt-4o`).
- Added regression coverage in `test_model_router.py`.

## 2. Workflow Gate Stricter Requirements (v4.2)
**Incident**: `test_workflows.py` was failing because it expected only one condition for completion, whereas v4.2 `completion_gates.yaml` requires BOTH `retro_written` AND `review_evidence_collected`.
**Root Cause**: Test drift during Stage 5 hardening.
**Resolution**: Updated tests to assert both conditions.
**Strict Rule**: Do not revert to single-condition gates. Both are required for CI stability.

## 3. Legacy Routing Artifacts
**Incident**: `routing_consistency_checker.py` was hard-coded to check `model_routing.json` which is now deprecated.
**Resolution**: Checker updated to use `router.yaml` as the canonical Source of Truth.
**Warning**: Never recreate `model_routing.json` as a source of truth. It may exist only as a generated shim for legacy external consumption.

## 4. Test Environment Drift
**Incident**: Integration tests failed due to environment mismatch and import errors when run via `unittest`.
**Resolution**: Switched canonical test runner to `uv run pytest`. This handles async tests and dependency resolution correctly.
**Rule**: Always use `uv run python scripts/swarmctl.py integration` which now invokes `pytest`.
