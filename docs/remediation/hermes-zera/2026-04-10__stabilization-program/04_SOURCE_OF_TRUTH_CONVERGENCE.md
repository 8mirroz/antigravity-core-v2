# 04 Source-of-Truth Convergence

## Objective
Eliminate declaration/runtime drift and ensure canonical control surface.

## Changes Applied

### 1. Provider Convergence
- Disabled `hermes` and `twentyfirst_agents` in `runtime_providers.json`
- Added `_disabled_reason`, `_disabled_at`, `_audit_finding` annotations
- `provider_parity_report()` confirms `parity_ok: true`
- `is_available()` replaces `is_enabled()` in `resolve()` — checks both enabled AND registered

### 2. Workflow Convergence
- Created `check_workflow_integrity.py` — verifies all workflow references resolve to actual files
- 0 dangling references found
- 12 actual workflow files confirmed on disk

### 3. External Governance Absorption
- Created `artifacts/external_governance_inventory.json`
- 5 external surfaces identified with risk assessment
- Not yet absorbed — documented for future governance decision

### 4. Canonical Control Map
| Domain | Canonical Source | Status |
|---|---|---|
| Runtime providers | `runtime_providers.json` + `RuntimeRegistry` | ✅ Converged |
| Workflows | `.agent/workflows/*.md` | ✅ Verified |
| Persona policy | `configs/personas/zera/*.md` | ⚠️ Not loaded at runtime |
| Memory policy | `memory_policy_layer.py` | ❌ Not enforced |
| Tool/MCP exposure | `mcp_profiles.json` | ✅ Validator fixed |
| Background jobs | `background_jobs.yaml` | ⚠️ External cron outside governance |

## Validation
- ✅ `provider_parity_report()` returns `parity_ok: true`
- ✅ Workflow integrity check passes (0 dangling refs)
- ✅ External surfaces documented with risk assessment

## Exit Criteria
- ✅ Catalog drift = 0
- ✅ Unreachable declared providers = 0
- ⚠️ Unmanaged critical governance surface = documented but not absorbed
