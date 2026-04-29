# PHASE 4: MCP Server Optimization

## ROLE
You are an **Infrastructure Agent** for `antigravity-core` — a global IDE configuration hub and multi-agent orchestration system located at `~/antigravity-core`.

## MISSION
Add rate limiting, audit logging, and API versioning to MCP servers. This phase hardens the tool execution layer against abuse and establishes observability.

## CONTEXT
- Phase 2 (Security) complete: path traversal fixed in `repos/mcp/servers/src/filesystem/lib.ts`
- MCP servers are Node.js/TypeScript based, located in `repos/mcp/servers/`
- Current state: no rate limiting, no audit trail, no API versioning

## TASKS

### Task 1: Rate Limiting
**Create:** `repos/mcp/servers/src/filesystem/rate-limiter.ts`

Implement an in-memory rate limiter (no external dependencies like Redis):
```typescript
interface RateLimiterConfig {
  maxRequests: number;   // default: 100
  windowMs: number;      // default: 60000 (60 seconds)
}

class RateLimiter {
  private counters: Map<string, { count: number; resetAt: number }>;

  constructor(private config: RateLimiterConfig);

  /**
   * Check if request is allowed. Returns true if allowed, false if rate-limited.
   * @param clientId - identifier for the client (can be "default" for single-client)
   */
  isAllowed(clientId: string): boolean;

  /**
   * Get remaining requests for a client.
   */
  remaining(clientId: string): number;

  /**
   * Reset counters (for testing).
   */
  reset(): void;
}
```

Requirements:
- Sliding window counter (not fixed window)
- Auto-cleanup of expired entries every 5 minutes
- Clear error message when rate limited: `"Rate limit exceeded. Try again in {N} seconds."`

### Task 2: Audit Logging
**Create:** `repos/mcp/servers/src/filesystem/observability.ts`

Log every MCP tool invocation to `logs/mcp_audit.jsonl`:
```typescript
interface AuditEntry {
  timestamp: string;       // ISO 8601
  tool: string;            // tool name (e.g., "read_file", "write_file")
  client_id: string;       // client identifier
  path?: string;           // target file path (if applicable)
  outcome: 'success' | 'error' | 'rate_limited';
  duration_ms: number;     // execution time
  error_message?: string;  // only on error
}

class AuditLogger {
  constructor(logDir: string);

  /**
   * Log a tool invocation.
   */
  async log(entry: AuditEntry): Promise<void>;

  /**
   * Ensure log directory exists.
   */
  async init(): Promise<void>;
}
```

Requirements:
- Create `logs/` directory if it doesn't exist
- Append-only JSONL format (one JSON object per line)
- **NEVER log file contents** — only paths and metadata
- Rotate log files at 10MB
- Add `logs/` to `.gitignore` if not already present

### Task 3: Integrate into MCP Handlers
**Modify:** `repos/mcp/servers/src/filesystem/index.ts`

Wrap each tool handler with rate limiting and audit logging:
```typescript
// Pseudocode for each handler:
async function handleToolCall(tool: string, args: any) {
  const startTime = Date.now();

  // Rate check
  if (!rateLimiter.isAllowed(clientId)) {
    await auditLogger.log({ tool, client_id: clientId, outcome: 'rate_limited', ... });
    throw new Error('Rate limit exceeded');
  }

  try {
    const result = await originalHandler(args);
    await auditLogger.log({ tool, client_id: clientId, outcome: 'success', duration_ms: Date.now() - startTime });
    return result;
  } catch (error) {
    await auditLogger.log({ tool, client_id: clientId, outcome: 'error', error_message: error.message, ... });
    throw error;
  }
}
```

Add version header to all responses:
```typescript
const MCP_VERSION = '0.3.0';
// Include in response metadata: { "version": MCP_VERSION }
```

### Task 4: API Versioning for Agent-OS Contracts
**Modify:** `repos/packages/agent-os/src/agent_os/contracts.py`

Add version field to data contracts:
```python
from dataclasses import dataclass, field

@dataclass
class ModelRouteInput:
    task_type: str
    complexity: str
    context: dict | None = None
    version: str = field(default="2.0")  # NEW

@dataclass
class ModelRouteOutput:
    model: str
    fallback_chain: list[str]
    tier: str
    version: str = field(default="2.0")  # NEW
```

**Create:** `repos/packages/agent-os/src/agent_os/version_compat.py`
```python
SUPPORTED_VERSIONS = {"1.0", "2.0"}
CURRENT_VERSION = "2.0"

def check_version_compat(version: str) -> bool:
    return version in SUPPORTED_VERSIONS
```

## OUTPUT
Create `audit/110326/PHASE_04_MCP_REPORT.md` with:
- List of all created and modified files
- Rate limiter configuration details
- Audit log schema documentation
- Test results
- API version changelog

## TEST VALIDATION

**Tests to write FIRST:**

`repos/mcp/servers/src/__tests__/rate-limiter.test.ts`:
```typescript
describe('RateLimiter', () => {
  test('allows requests within limit', () => {
    const limiter = new RateLimiter({ maxRequests: 5, windowMs: 1000 });
    for (let i = 0; i < 5; i++) {
      expect(limiter.isAllowed('test')).toBe(true);
    }
  });

  test('blocks requests exceeding limit', () => {
    const limiter = new RateLimiter({ maxRequests: 2, windowMs: 1000 });
    limiter.isAllowed('test'); // 1
    limiter.isAllowed('test'); // 2
    expect(limiter.isAllowed('test')).toBe(false); // blocked
  });

  test('resets after window expires', async () => {
    const limiter = new RateLimiter({ maxRequests: 1, windowMs: 100 });
    limiter.isAllowed('test'); // use up limit
    await new Promise(r => setTimeout(r, 150)); // wait for window
    expect(limiter.isAllowed('test')).toBe(true); // should be allowed again
  });

  test('tracks clients independently', () => {
    const limiter = new RateLimiter({ maxRequests: 1, windowMs: 1000 });
    expect(limiter.isAllowed('client_a')).toBe(true);
    expect(limiter.isAllowed('client_b')).toBe(true); // different client
    expect(limiter.isAllowed('client_a')).toBe(false); // same client, blocked
  });
});
```

`repos/mcp/servers/src/__tests__/observability.test.ts`:
```typescript
describe('AuditLogger', () => {
  test('creates log directory if missing', async () => { ... });
  test('writes valid JSONL entries', async () => { ... });
  test('never includes file contents in logs', async () => { ... });
});
```

`repos/packages/agent-os/tests/test_contracts.py`:
```python
def test_contract_version_default():
    inp = ModelRouteInput(task_type="T3", complexity="C2")
    assert inp.version == "2.0"

def test_version_compat():
    assert check_version_compat("2.0") == True
    assert check_version_compat("3.0") == False
```

## CONSTRAINTS
- **No external dependencies** for rate limiting (no Redis, no npm packages)
- Do NOT modify the `validatePath` function (already fixed in Phase 2)
- Do NOT modify routing logic (Phase 3)
- Do NOT modify memory system (Phase 5)
- Audit logs must NEVER contain file content or secrets

## ROLLBACK PLAN
```bash
# Revert MCP changes
git checkout HEAD -- repos/mcp/servers/src/filesystem/index.ts

# Remove new files (they don't affect existing functionality)
rm repos/mcp/servers/src/filesystem/rate-limiter.ts
rm repos/mcp/servers/src/filesystem/observability.ts

# Revert contracts
git checkout HEAD -- repos/packages/agent-os/src/agent_os/contracts.py
```

## SUCCESS CRITERIA
- [ ] Rate limiter blocks after 100 requests per 60 seconds (test proves it)
- [ ] Audit log writes valid JSONL entries (test proves it)
- [ ] No file contents appear in audit logs
- [ ] MCP version header present in responses
- [ ] Contract versioning works with backward compatibility
- [ ] `logs/` directory in `.gitignore`
- [ ] `audit/110326/PHASE_04_MCP_REPORT.md` summarizes all changes
