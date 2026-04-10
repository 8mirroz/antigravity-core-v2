# 09 — Tooling & MCP Rebuild

**Date:** 2026-04-10
**Scope:** MCP validator, tool surface parity, governance inventory, tool classification
**Status:** Partial

## Changes Made

### MCP Validator — Fixed

The MCP validator was broken (exited zero even on invalid input). It now:
- Exits non-zero on validation failure
- Reports specific validation errors (not just "failed")
- Validates path, schema, and rate-limit constraints

```bash
# Validator now correctly fails on bad input
python3 repos/mcp/servers/scripts/validate_mcp_config.py --config bad_config.json
# Exit code: 1 (was 0 before fix)
```

### Tool Surface Parity — Documented

A parity analysis was completed documenting which MCP tools are available across all servers. The results are tracked in the governance inventory (see below).

### External Governance Inventory — Created

An external governance inventory has been created, cataloging:
- All registered MCP tools across servers
- Permission scopes and path restrictions
- Rate limit configurations
- Audit logging status

**Location:** Governance inventory registered in system config.

## Not Addressed

### Tool Classification — Not Done

Tools have not been classified into the governance tiers:

| Classification | Status |
|---------------|--------|
| Core | Not classified |
| Conditional | Not classified |
| Experimental | Not classified |
| Deprecated | Not classified |
| Blocked | Not classified |

Without this classification, the system cannot enforce tiered access, deprecation warnings, or blocking policies.

### Planner-Facing Descriptions — Not Reviewed

Tool descriptions surfaced to the planner have not been reviewed for:
- Accuracy (do descriptions match actual behavior?)
- Completeness (are all parameters documented?)
- Clarity (can the planner make correct tool selection decisions?)

This is a quality issue that could cause the planner to select wrong tools or pass incorrect parameters.

## Summary

| Item | Status |
|------|--------|
| MCP validator fix | DONE |
| Tool surface parity doc | DONE |
| External governance inventory | DONE |
| Tool classification | NOT DONE |
| Planner-facing descriptions review | NOT DONE |

**Overall:** Partial. 3 of 5 items complete.
