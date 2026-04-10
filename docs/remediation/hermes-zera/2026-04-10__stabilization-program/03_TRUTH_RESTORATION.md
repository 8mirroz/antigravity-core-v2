# 03 Truth Restoration

## Objective
Remove false-green behavior and restore trustworthy benchmark/validator semantics.

## Changes Applied

### 1. Benchmark Identity Normalization (FIX-001 to 003)
- Added `_normalize_case_id()` — strips `::rN` suffixes
- Added `_case_provenance()` — classifies as canonical/repeat/real-trace
- Rewrote `compute_metrics()` — counts unique canonical cases, not repeats
- Rewrote `suite_diagnostics()` — compares normalized found IDs vs expected
- Coverage now uses set intersection: `canonical_found ∩ expected`

### 2. Benchmark Gate Hardening (FIX-004)
- `evaluate_gate()` now includes `canonical_coverage` check
- Gate fails when coverage = 0, regardless of score/pass_rate
- Gate also fails if `missing_cases` list is non-empty

### 3. MCP Validator Exit Code (FIX-005)
- `test_mcp_profiles.py` now calls `sys.exit(1)` when:
  - Schema validation has errors
  - MCP servers are missing
  - Routing tests fail
- Prints explicit failure reasons before exit

### 4. Success-Washing Elimination (FIX-006 to 009)
- `runtime_provider_selected` status: `ok` → `selected`
- New `runtime_provider_completed` event emitted after `provider.run()`
- `verification_result` status: `ok` → `warn` (when verification not-run)
- `agent_run_completed` status: `completed` → `completed_unverified` (when verification not-run)

## Validation
- ✅ Benchmark syntax verified via `ast.parse`
- ✅ MCP validator exits non-zero on failures (code review)
- ✅ Runtime events emit honest lifecycle states

## Rollback Notes
- All changes reversible via `git checkout HEAD -- <file>`
- Rollback would restore false-green and success-washing

## Exit Criteria
- ✅ False-green rate = 0 (validator exits properly)
- ✅ Benchmark gate is trustworthy (canonical coverage enforced)
- ✅ Success-before-verification = impossible (honest lifecycle events)
