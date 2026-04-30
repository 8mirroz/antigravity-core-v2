# Global Remediation Input Report v2
**Project**: Antigravity Core  
**Timestamp**: 2026-04-29 18:15  
**Stage**: 5 — Refactor / Stabilization  
**Context**: Post-Hygiene Migration Recovery  
**Primary Objective**: Convert unstable post-migration test state into a governed, reproducible, CI-ready stabilization baseline.

---

## 0. Executive Status

The core system has been partially restored after repository hygiene migration.

Confirmed fixed during current session:
- **Environment**: Standardized on `uv run pytest` as canonical runner.
- **Legacy Checker**: `routing_consistency_checker.py` migrated to `router.yaml` SoT; no longer requires `model_routing.json`.
- **Governance**: `test_workflows.py` synchronized with stricter v4.2 gates.
- **Routing**: `UnifiedRouter` fixed to handle raw model IDs and priority resolution.
- **Compatibility**: Minimal `antigravity_eggent_pack` restored for legacy adapter tests.

Current blockers:
- 51 failures / 14 errors remaining in the integration suite.
- Need systematic classification of these remaining failures.

---

## 1. Canonical Source of Truth

### 1.1 Runtime / Orchestration
Canonical routing source: `configs/orchestrator/router.yaml` (v4.2).
Deprecated artifact: `model_routing.json` (treated as shim only).

### 1.2 Environment
Authoritative runner: `uv run pytest`.
System python3 is strictly for bootstrap/diagnostics.

### 1.3 Governance Logic
Stricter gates (e.g., `review_evidence_collected`) are now REQUIRED for C4/C5.
Tests asserting weaker behavior must be updated, not the configs.

---

## 2. Findings Table (Updated)

| ID | Category    | Status |   Severity | Finding                                                       | Required Action                                   |
| -- | ----------- | -----: | ---------: | ------------------------------------------------------------- | ------------------------------------------------- |
| F1 | Governance  |  FIXED |          - | Missing rule files restored                                   | Regression coverage maintained                    |
| F2 | Handoff     |  FIXED |          - | C4/C5 schema mismatch repaired                                | -                                                 |
| F3 | Workflow    |  FIXED |          - | Broken `.agent/workflows` symlink restored                    | -                                                 |
| F4 | Runtime     |  FIXED |          - | UnifiedRouter priority logic error                            | Verified via `test_model_router.py`               |
| F5 | Consistency |  FIXED |          - | Legacy checker drift (model_routing.json)                     | Migrated to `router.yaml`                         |
| F6 | Tests       |   FAIL |       HIGH | Remaining 51 failures (Test Drift vs Real Bugs)               | **Classification REQUIRED**                       |
| F7 | Tests       |   FAIL |   CRITICAL | Remaining 14 errors (mostly env/import noise)                 | Fix canonical imports/paths                       |

---

## 3. Remediation Decision Tree

For every failure/error:
1. **ENV_ERROR**: Fix environment/runner (e.g., missing dev dep).
2. **LEGACY_CHECKER**: Migrate to `router.yaml`.
3. **TEST_EXPECTATION_DRIFT**: Update test to match strict v4.2 governance.
4. **CONFIG_CONTRACT_MISMATCH**: Align implementation with config.
5. **REAL_RUNTIME_BUG**: Minimal patch + regression test.

---

## 4. Required Quality Gates
- **G1**: No dependency/import errors remain.
- **G2**: `uv run pytest` is the single source of truth for test results.
- **G3**: No architectural weakening (configs remain strict).
- **G4**: Every change documented in `regression-memory`.
