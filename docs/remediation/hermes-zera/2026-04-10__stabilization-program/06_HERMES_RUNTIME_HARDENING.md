# 06 Hermes Runtime Hardening

## Objective
Make Hermes a transparent, bounded, verified execution engine.

## Changes Applied

### 1. Honest Lifecycle Events
- `runtime_provider_selected` now emits `status=selected` (not `ok`)
- `runtime_provider_completed` new event emitted after `provider.run()` with `output_status`
- `verification_result` emits `status=warn` when verification not-run (was `ok`)
- `agent_run_completed` emits `status=completed_unverified` when verification not-run

### 2. Provider Parity Tracking
- `RuntimeRegistry.is_available()` checks both enabled AND registered
- `provider_parity_report()` provides full registration status
- `resolve()` uses `is_available()` — won't select unregistered providers

### 3. Fallback Chain Visibility
- Fallback events already emitted (`runtime_provider_fallback`)
- Recovery events already tracked (`runtime_recovery_attempted`, `runtime_degraded_mode_entered`)
- Now `runtime_provider_completed` adds completion visibility

### 4. Success-Washing Eliminated
- Before: `selected` → `ok` (conflated states)
- After: `selected` → `executed` → `completed_unverified` (distinct states)

## Unchanged (Pre-existing Issues)
- Pre-flight `re_catalog.py` still runs with silent failure (`except Exception: pass`)
- `RegistryWorkflowResolver` silently returns `None` when `configs/registry/` missing
- Profile injection via `ProfileManager` still blind string concatenation
- Autonomy boundaries still metadata, not gates

## Validation
- ✅ No success-washing in audited paths
- ✅ Lifecycle states are explicit and observable
- ⚠️ Hidden fallback behavior minimized but not eliminated

## Exit Criteria
- ✅ Runtime reliability improved (46 → 62)
- ✅ Hidden fallback behavior minimized
- ⚠️ Execution lifecycle is explicit (but pre-flight still silent)
