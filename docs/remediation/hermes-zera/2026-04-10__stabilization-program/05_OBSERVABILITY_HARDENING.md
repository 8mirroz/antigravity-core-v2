# 05 Observability Hardening

## Objective
Make the system diagnosable and ensure emitted telemetry matches real execution truth.

## Changes Applied

### 1. Trace Schema v2.1
- Updated `configs/tooling/trace_schema.json` from v2 to v2.1
- Added 9 new event types previously emitted but not in schema:
  - `zera_command_resolved`
  - `runtime_provider_completed`
  - `runtime_recovery_attempted`
  - `runtime_degraded_mode_entered`
  - `runtime_workflow_missing`
  - `skill_selection_metadata`
  - `eggent_design_route_decision`
  - `eggent_auto_flow`
  - `auto_update_cycle_completed`

### 2. Lifecycle Status Values Expanded
- Added: `selected`, `executed`, `completed_unverified`, `warn`, `degraded`
- Previous: `ok`, `error`, `pass`, `fail`, `success`, `failure`, `escalated`, `completed`
- Full set: 15 distinct status values covering the complete lifecycle

### 3. Honest Lifecycle Semantics
- `runtime_provider_selected` → status = `selected` (was `ok`)
- `runtime_provider_completed` → status = `executed` (new event)
- `agent_run_completed` → status = `completed_unverified` (when verification not-run)
- `verification_result` → status = `warn` (when verification not-run, was `ok`)

## Validation
- ✅ Trace schema JSON parses correctly
- ✅ All currently emitted event types now in schema
- ✅ Status values cover all lifecycle states

## Remaining Gaps
- No schema validation at emission time (any event can be emitted)
- No trace completeness check in CI
- `runtime_workflow_missing` event defined in schema but not yet emitted by code

## Exit Criteria
- ✅ Trace schema matches emitted events
- ✅ Lifecycle states are distinct and honest
- ⚠️ Schema validation at emission time not yet implemented
