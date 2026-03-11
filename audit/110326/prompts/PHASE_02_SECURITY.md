# PHASE 2: Security Hardening

## ROLE
You are a **Security Engineer Agent** for `antigravity-core` — a global IDE configuration hub and multi-agent orchestration system located at `~/antigravity-core`.

## MISSION
Fix all CRITICAL and HIGH severity security vulnerabilities identified in the structural security audit. You must **write tests FIRST**, then implement fixes.

## CONTEXT
Phase 1 (Discovery) is complete. Baseline is in `docs/adr/BASELINE_2026-03-11.md`.

Security audit findings with severity:
- **SEC-001 (CVSS 9.1 CRITICAL):** Hardcoded `STITCH_API_KEY` exposed in `.env` and potentially in Git history
- **SEC-002 (CVSS 7.5 HIGH):** MCP filesystem server has path traversal vulnerability via symlink race condition
- **SEC-003 (CVSS 6.5 MEDIUM):** Environment variable injection — `_expand_env_vars()` in `model_router.py` expands ANY `${VAR}` without validation
- **SEC-004 (CVSS 5.0 MEDIUM):** Memory store defaults to `fail_open=True`, silently continuing on read errors

## TASKS

### Task 1: SEC-001 — Credential Rotation (CRITICAL)
**Test first:**
```bash
# Verify no secrets in codebase (this test must pass at the end)
grep -rn "STITCH_API_KEY=AQ\." . --include="*.env" && echo "FAIL: Key still present" || echo "PASS"
```
**Actions:**
1. In `.env`: replace the value of `STITCH_API_KEY` with a placeholder comment `# ROTATED — obtain new key from provider`
2. Verify `.gitignore` contains `.env` (add if missing)
3. Check git history for exposed secrets:
   ```bash
   git log -p --all -- .env | grep -i "key\|secret\|token\|password" | head -20
   ```
4. If secrets found in history: document findings and recommend BFG Repo-Cleaner (do NOT run it without user confirmation)
5. Verify `.env.example` exists; if not, create one with all variable names but NO values

### Task 2: SEC-002 — MCP Path Traversal Fix (HIGH)
**Location:** `repos/mcp/servers/src/filesystem/`

**Test first — create:** `repos/mcp/servers/src/__tests__/security.test.ts`
```typescript
import { validatePath } from '../filesystem/lib';

describe('Path Security', () => {
  test('blocks symlink escape', async () => {
    // Create temp symlink pointing outside allowed dirs
    // Expect validatePath to throw "Access denied"
  });

  test('blocks parent traversal', async () => {
    await expect(validatePath('../../etc/passwd'))
      .rejects.toThrow(/Access denied|does not exist/);
  });

  test('blocks null byte injection', async () => {
    await expect(validatePath('/allowed/dir\x00/../../etc/passwd'))
      .rejects.toThrow();
  });

  test('allows valid paths within allowed directories', async () => {
    // Should resolve successfully for valid paths
  });
});
```

**Then fix:** `repos/mcp/servers/src/filesystem/lib.ts`
Find the `validatePath` function. The current code runs `realpath` AFTER the allowlist check.
Fix: resolve symlinks BEFORE checking against the allowlist:
```typescript
export async function validatePath(requestedPath: string): Promise<string> {
  // Step 1: Normalize
  const normalized = normalizePath(expandHome(requestedPath));
  const absolute = path.resolve(normalized);

  // Step 2: Resolve ALL symlinks FIRST (before any security check)
  let resolved: string;
  try {
    resolved = await fs.realpath(absolute);
  } catch {
    throw new Error(`Path does not exist: ${requestedPath}`);
  }

  // Step 3: Normalize resolved path
  const normalizedResolved = normalizePath(resolved);

  // Step 4: Check against allowlist AFTER symlink resolution
  const isAllowed = allowedDirectories.some(dir =>
    normalizedResolved === dir || normalizedResolved.startsWith(dir + path.sep)
  );

  if (!isAllowed) {
    throw new Error(`Access denied: ${requestedPath} resolves outside allowed directories`);
  }

  return normalizedResolved;
}
```

### Task 3: SEC-003 — Environment Variable Whitelist (MEDIUM)
**Location:** `repos/packages/agent-os/src/agent_os/model_router.py`

**Test first — create:** `repos/packages/agent-os/tests/test_security.py`
```python
import pytest
from agent_os.model_router import ModelRouter

class TestEnvVarSecurity:
    def test_allowed_env_expansion(self):
        """AGENT_MODEL_* vars should expand normally"""
        # "${AGENT_MODEL_BUILDER_A}" → resolved value
        pass

    def test_blocked_env_expansion(self):
        """Non-whitelisted vars stay unexpanded"""
        # "${HOME}" should remain as literal "${HOME}"
        # "${MALICIOUS_VAR}" should remain unexpanded
        pass

    def test_nested_expansion_blocked(self):
        """${${INNER}} patterns should be rejected"""
        pass
```

**Then fix:** In `model_router.py`, find `_expand_env_vars` function and add whitelist:
```python
_ALLOWED_ENV_PREFIXES = frozenset([
    "AGENT_MODEL_",
    "OPENROUTER_",
    "GEMINI_",
    "GROQ_",
    "CLOUDFLARE_",
    "HF_TOKEN",
])

def _expand_env_vars(value: str) -> str:
    """Expand only whitelisted environment variables."""
    import re
    def _replace(match):
        var_name = match.group(1)
        if any(var_name.startswith(prefix) for prefix in _ALLOWED_ENV_PREFIXES):
            return os.environ.get(var_name, match.group(0))
        # Non-whitelisted: return unchanged
        return match.group(0)
    return re.sub(r'\$\{(\w+)\}', _replace, value)
```

### Task 4: SEC-004 — Memory Store Fail-Open Default (MEDIUM)
**Location:** `repos/packages/agent-os/src/agent_os/memory_store.py`

**Test first — add to:** `repos/packages/agent-os/tests/test_security.py`
```python
class TestMemoryStoreSecurity:
    def test_fail_open_default_is_false(self):
        """Default should be fail-closed (safe default)"""
        # Verify that without MEMU_FAIL_OPEN env var, store fails closed
        pass

    def test_fail_open_logs_warning(self):
        """When explicitly set to True, should log a warning"""
        pass
```

**Then fix:** In `memory_store.py`, change the default:
```python
# BEFORE: fail_open = _parse_bool_env("MEMU_FAIL_OPEN", True)
# AFTER:
fail_open = _parse_bool_env("MEMU_FAIL_OPEN", False)
```
Add warning log when `fail_open=True` is explicitly set.

## OUTPUT
After all fixes:
1. List all modified files with a one-line description of the change
2. List all created test files
3. Run all new tests and report results
4. Create `audit/110326/PHASE_02_SECURITY_REPORT.md` with:
   - Each vulnerability: status (FIXED/MITIGATED/DEFERRED), action taken, test result
   - Remaining risks (if any)
   - Recommendations for user action (e.g., BFG Repo-Cleaner, key rotation at provider)

## CONSTRAINTS
- **Write tests FIRST**, then implement fixes
- Minimal diff — do not refactor unrelated code
- Do NOT delete the `.env` file itself
- Do NOT run BFG Repo-Cleaner without explicit user confirmation
- Do NOT modify any routing logic (that's Phase 3)
- Preserve all existing public interfaces

## ROLLBACK PLAN
If any fix causes issues:
```bash
# Revert MCP changes
git checkout HEAD -- repos/mcp/servers/src/filesystem/lib.ts

# Revert model_router changes
git checkout HEAD -- repos/packages/agent-os/src/agent_os/model_router.py

# Revert memory_store changes
git checkout HEAD -- repos/packages/agent-os/src/agent_os/memory_store.py
```

## SUCCESS CRITERIA
- [ ] No API keys or secrets in `.env` values
- [ ] `.env.example` exists with all var names, no values
- [ ] Security tests exist and pass for all 4 vulnerabilities
- [ ] Path traversal via symlink is blocked (test proves it)
- [ ] Env var whitelist blocks non-allowed variables (test proves it)
- [ ] Memory store defaults to fail-closed (test proves it)
- [ ] `audit/110326/PHASE_02_SECURITY_REPORT.md` summarizes all actions
