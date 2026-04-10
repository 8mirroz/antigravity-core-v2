# 09 Tooling / MCP Rebuild

## Objective
Make tool/MCP surface planner-friendly, reliable, bounded, and testable.

## Changes Applied

### 1. MCP Validator Fixed (FIX-005)
- `scripts/internal/test_mcp_profiles.py` now exits non-zero on:
  - Schema validation errors
  - Missing MCP servers
  - Routing test failures
- Previously exited 0 regardless of failures (false-green)

### 2. External Governance Inventoried
- `artifacts/external_governance_inventory.json` catalogs 5 external surfaces
- Includes Hermes profile, Gemini MCP config, Zera cron sidecars
- Risk assessment: 1 critical, 2 high, 2 medium

## Not Addressed

### Tool Classification
- Not classified into: core, conditional, experimental, deprecated, blocked
- No planner-facing description review
- No tool contract tests for critical surface

### Parity Issues
- Repo `mcp_profiles.json` under-describes live client surface vs Gemini config
- Hermes and Gemini adapters share semantics refs but not verified common tool surface
- Tool discoverability partial — names split across config, scripts, operator profiles

### Dead/Duplicate Tools
- Not yet audited for removal
- Low-value confusing tools not demoted

## Exit Criteria
- ✅ MCP validator no longer false-green
- ⚠️ Critical tool surface not fully contract-tested
- ⚠️ Parity issues documented but not resolved
- ❌ Tool classification not done
