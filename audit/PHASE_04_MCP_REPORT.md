# Phase 4: MCP Server Optimization — Report

## Summary
Added rate limiting, audit logging, and API versioning to the MCP filesystem server and agent-os contracts.

## Files Created (5)
| File | Purpose |
|------|---------|
| `repos/mcp/servers/src/filesystem/rate-limiter.ts` | In-memory sliding window rate limiter (100 req/60s default) |
| `repos/mcp/servers/src/filesystem/observability.ts` | Append-only JSONL audit logger with 10MB rotation |
| `repos/mcp/servers/src/filesystem/__tests__/rate-limiter.test.ts` | 6 vitest tests for rate limiter |
| `repos/mcp/servers/src/filesystem/__tests__/observability.test.ts` | 4 vitest tests for audit logger |
| `repos/packages/agent-os/src/agent_os/version_compat.py` | Version compatibility constants and checker |

## Files Modified (3)
| File | Change |
|------|--------|
| `repos/mcp/servers/src/filesystem/index.ts` | Bumped version to 0.3.0, integrated rate limiter + audit logger via `withAudit()` wrapper on all 14 tool handlers |
| `repos/packages/agent-os/src/agent_os/contracts.py` | Added `version: str = "2.0"` to `ModelRouteInput` and `ModelRouteOutput` |
| `repos/packages/agent-os/tests/test_contracts.py` | 7 unittest tests for version defaults and version_compat |

## Test Results
- **rate-limiter.test.ts**: 6/6 passed
- **observability.test.ts**: 4/4 passed
- **test_contracts.py**: 7/7 passed
- **lib.test.ts** (existing): 45/45 passed
- **security.test.ts** (existing): 4/4 passed
- **test_model_router.py** (existing): pre-existing failures (missing config file, unrelated)

## Key Design Decisions
- **`withAudit()` higher-order function**: Wraps each tool handler with rate check + audit logging, keeping handler logic untouched
- **Single client ID**: MCP stdio transport serves one client, so rate limiting uses `"default"` as client ID
- **No file contents in logs**: `AuditEntry` interface deliberately excludes content fields
- **Cleanup timer**: Rate limiter auto-cleans expired entries every 5 minutes with `unref()` to avoid blocking Node exit
