# Phase 2: Security Hardening — Report

**Date:** 2026-03-11
**Phase:** 2 of 10

---

## Vulnerability Summary

| ID | Severity | CVSS | Status | Action |
|---|---|---:|---|---|
| SEC-001 | CRITICAL | 9.1 | **FIXED** | Hardcoded API key removed from `.env` |
| SEC-002 | HIGH | 7.5 | **FIXED** | `validatePath` reordered: symlinks resolved before allowlist check |
| SEC-003 | MEDIUM | 6.5 | **FIXED** | Env var expansion restricted to whitelist of allowed prefixes |
| SEC-004 | MEDIUM | 5.0 | **FIXED** | `MEMU_FAIL_OPEN` default changed from `True` to `False` |

---

## SEC-001: Credential Rotation (CRITICAL)

**Finding:** `STITCH_API_KEY=AQ.Ab8RN6JdUl49LOxugYH7zYAwX4ZU7AW8A94AoourNnKAlorFbA` was hardcoded in `.env`.

**Actions taken:**
1. Replaced the key value with empty placeholder + rotation comment
2. Verified `.gitignore` contains `.env` (line 2) — confirmed
3. Verified `.env.example` exists with all variable names and no values — confirmed
4. Git history check: repository has no `.git` directory (not initialized as a git repo), so no history leak exists. BFG Repo-Cleaner is not applicable.

**Verification:** `grep -rn "STITCH_API_KEY=AQ\." . --include="*.env"` → PASS (no matches)

**Remaining risk:** The old key value (`AQ.Ab8...`) should be rotated at the Stitch provider. The key in this report is already exposed in the previous `.env` state.

---

## SEC-002: MCP Path Traversal Fix (HIGH)

**Finding:** `validatePath()` in `lib.ts` checked the allowlist BEFORE resolving symlinks, creating a TOCTOU race condition.

**Fix:** Removed the pre-resolution allowlist check. Now `fs.realpath()` is called FIRST, and the resolved path is checked against the allowlist AFTER symlink resolution.

**Files modified:**
- `repos/mcp/servers/src/filesystem/lib.ts` — `validatePath` function reordered
- `repos/mcp/servers/src/filesystem/__tests__/lib.test.ts` — updated error message matcher for existing test

**Test file created:** `repos/mcp/servers/src/filesystem/__tests__/security.test.ts`

**Test results:** 4/4 passed
- ✅ blocks symlink escape outside allowed directories
- ✅ blocks parent traversal (`../../etc/passwd`)
- ✅ blocks null byte injection
- ✅ allows valid paths within allowed directories

**Existing tests:** 45/45 passed (no regressions)

---

## SEC-003: Environment Variable Whitelist (MEDIUM)

**Finding:** `_expand_env_vars()` in `model_router.py` expanded ANY `$VAR` or `${VAR}` pattern without restriction.

**Fix:** Added `_ALLOWED_ENV_PREFIXES` frozenset. Only variables matching allowed prefixes (`AGENT_MODEL_`, `AGENT_PLATFORM_`, `AGENT_LANE_`, `OPENROUTER_`, `GEMINI_`, `GROQ_`, `CLOUDFLARE_`, `HF_TOKEN`) are expanded. All others are returned as-is.

**Files modified:**
- `repos/packages/agent-os/src/agent_os/model_router.py` — added whitelist + modified `_expand_env_vars`

**Test results:** 5/5 passed (SEC-003 tests)
- ✅ AGENT_MODEL_* vars expand normally
- ✅ OPENROUTER_* vars expand
- ✅ Non-whitelisted vars (HOME, MALICIOUS_VAR) stay unexpanded
- ✅ Nested expansion patterns handled safely
- ✅ Whitelist contains expected prefixes

**Existing tests:** 5/5 passed (no regressions in `test_model_router.py`)

---

## SEC-004: Memory Store Fail-Open Default (MEDIUM)

**Finding:** `_parse_bool_env("MEMU_FAIL_OPEN", True)` defaulted to fail-open, silently continuing on cloud backend errors.

**Fix:** Changed default to `False`. Added `logger.warning` when `fail_open=True` is explicitly enabled.

**Files modified:**
- `repos/packages/agent-os/src/agent_os/memory_store.py` — default changed, warning log added

**Test results:** 3/3 passed (SEC-004 tests)
- ✅ Default is fail-closed (False)
- ✅ Explicit `true` is accepted
- ✅ Explicit `false` returns False

---

## Files Modified

| File | Change |
|---|---|
| `.env` | Removed hardcoded STITCH_API_KEY value |
| `repos/mcp/servers/src/filesystem/lib.ts` | Reordered validatePath: resolve symlinks before allowlist check |
| `repos/mcp/servers/src/filesystem/__tests__/lib.test.ts` | Updated error message matcher for compatibility |
| `repos/packages/agent-os/src/agent_os/model_router.py` | Added env var expansion whitelist |
| `repos/packages/agent-os/src/agent_os/memory_store.py` | Changed fail_open default to False, added warning log |

## Files Created

| File | Purpose |
|---|---|
| `repos/mcp/servers/src/filesystem/__tests__/security.test.ts` | SEC-002 path traversal tests (vitest) |
| `repos/packages/agent-os/tests/test_security.py` | SEC-003 + SEC-004 security tests (unittest) |

## Recommendations for User Action

1. **Rotate the Stitch API key** at the provider — the old key (`AQ.Ab8...`) should be considered compromised
2. **Update `.env.example`** line 19: change `MEMU_FAIL_OPEN=true` to `MEMU_FAIL_OPEN=false` to reflect the new safe default
3. If this repo is ever pushed to a remote with git history, run **BFG Repo-Cleaner** to scrub any previously committed secrets
