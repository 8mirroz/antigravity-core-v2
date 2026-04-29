# REMEDIATION ROADMAP
**Project:** antigravity-core  
**Priority:** CRITICAL → HIGH → MEDIUM  
**Timeline:** 4-6 weeks to production-ready  

---

## PHASE 1: EMERGENCY SECURITY FIXES (3 days)

### Day 1: Credential Rotation
```bash
# 1. Revoke exposed key
curl -X POST https://stitch.api/v1/keys/revoke \
  -H "Authorization: Bearer AQ.Ab8RN6JdUl49LOxugYH7zYAwX4ZU7AW8A94AoourNnKAlorFbA"

# 2. Generate new key (store in 1Password/Vault)
NEW_KEY=$(stitch-cli keys create --name "antigravity-prod")

# 3. Update .env (local only, never commit)
echo "STITCH_API_KEY=${NEW_KEY}" > .env

# 4. Verify .gitignore
grep -q "^\.env$" .gitignore || echo ".env" >> .gitignore

# 5. Install git-secrets
git secrets --install
git secrets --register-aws
git secrets --add 'STITCH_API_KEY=.*'
```

### Day 2: MCP Path Validation Fix
```typescript
// repos/mcp/servers/src/filesystem/lib.ts
export async function validatePath(requestedPath: string): Promise<string> {
  const normalized = normalizePath(expandHome(requestedPath));
  const absolute = path.resolve(normalized);
  
  // FIX: Resolve symlinks BEFORE allowlist check
  let resolved: string;
  try {
    resolved = await fs.realpath(absolute);
  } catch {
    throw new Error(`Path does not exist: ${requestedPath}`);
  }
  
  const normalizedResolved = normalizePath(resolved);
  
  // Check if resolved path is within allowed directories
  const isAllowed = allowedDirectories.some(dir => 
    normalizedResolved === dir || normalizedResolved.startsWith(dir + path.sep)
  );
  
  if (!isAllowed) {
    throw new Error(`Access denied: ${requestedPath} resolves outside allowed directories`);
  }
  
  return normalizedResolved;
}
```

### Day 3: Environment Variable Whitelist
```python
# repos/packages/agent-os/src/agent_os/model_router.py
_ALLOWED_ENV_PREFIXES = frozenset([
    "AGENT_MODEL_",
    "OPENROUTER_",
    "GEMINI_",
    "GROQ_",
    "CLOUDFLARE_",
    "HF_TOKEN",
])

def _expand_env_vars(text: str) -> str:
    def _replace(match: re.Match[str]) -> str:
        var_name = match.group(1) or match.group(2)
        if not var_name:
            return match.group(0)
        
        # Whitelist check
        if not any(var_name.startswith(prefix) for prefix in _ALLOWED_ENV_PREFIXES):
            logger.warning(f"Blocked env var expansion: {var_name}")
            return match.group(0)
        
        return os.getenv(var_name, match.group(0))
    
    return _ENV_VAR_PATTERN.sub(_replace, text)
```

---

## PHASE 2: ROUTING CONSOLIDATION (2 weeks)

### Week 1: Deprecation Warnings
```python
# repos/packages/agent-os/src/agent_os/model_router.py
class ModelRouter:
    def __init__(self, repo_root: Path, **kwargs):
        self.repo_root = Path(repo_root)
        
        # Check for legacy files
        legacy_path = self.repo_root / ".agent/config/model_router.yaml"
        if legacy_path.exists():
            warnings.warn(
                "Legacy router.yaml detected. Support ends 2026-06-01. "
                "Migrate to configs/orchestrator/router.yaml",
                DeprecationWarning,
                stacklevel=2
            )
        
        # Validate v4 vs legacy consistency
        if self._has_routing_conflict():
            raise ModelRouterError(
                "v4 and legacy routing disagree. Set ROUTER_MODE=v4 or remove legacy files."
            )
```

### Week 2: Migration Script
```python
# repos/packages/agent-os/scripts/migrate_routing_to_v4.py
#!/usr/bin/env python3
"""Migrate legacy routing configs to v4 orchestrator format."""

def migrate_legacy_to_v4(repo_root: Path) -> dict[str, Any]:
    legacy = parse_simple_yaml((repo_root / ".agent/config/model_router.yaml").read_text())
    
    v4_models = {"version": "4.0", "models": {}}
    
    for tier, config in legacy.get("tiers", {}).items():
        for idx, model in enumerate(config.get("models", [])):
            alias = f"AGENT_MODEL_{tier.upper()}_{idx+1}"
            v4_models["models"][alias] = model
    
    return v4_models

if __name__ == "__main__":
    repo_root = Path(__file__).parents[4]
    result = migrate_legacy_to_v4(repo_root)
    
    out_path = repo_root / "configs/orchestrator/models.migrated.yaml"
    out_path.write_text(yaml.dump(result))
    print(f"✅ Migrated to {out_path}")
```

---

## PHASE 3: API VERSIONING (1 week)

### Versioned Contracts
```python
# repos/packages/agent-os/src/agent_os/contracts.py
from typing import Literal

@dataclass
class ModelRouteInput:
    version: Literal["2.0"] = "2.0"  # Add version field
    task_type: str
    complexity: str
    token_budget: int
    cost_budget: float
    preferred_models: list[str] = field(default_factory=list)

@dataclass
class ModelRouteOutput:
    version: Literal["2.0"] = "2.0"
    task_type: str
    complexity: str
    model_tier: str
    primary_model: str
    fallback_chain: list[str]
    max_input_tokens: int
    max_output_tokens: int
    route_reason: str
    provider_topology: str
    routing_source: str = "v4"
    orchestration_path: str | None = None
    telemetry: dict[str, Any] = field(default_factory=dict)
    
    def to_dict(self) -> dict[str, Any]:
        data = asdict(self)
        data["_contract_version"] = self.version
        return data
```

### Version Compatibility Check
```python
# repos/packages/agent-os/src/agent_os/version_compat.py
SUPPORTED_VERSIONS = {"1.0", "2.0"}
CURRENT_VERSION = "2.0"

def validate_contract_version(data: dict[str, Any], contract_name: str) -> None:
    version = data.get("version", "1.0")
    if version not in SUPPORTED_VERSIONS:
        raise ValueError(
            f"{contract_name} version {version} not supported. "
            f"Supported: {SUPPORTED_VERSIONS}"
        )
```

---

## PHASE 4: MCP HARDENING (1 week)

### Rate Limiting
```typescript
// repos/mcp/servers/src/filesystem/rate-limiter.ts
import { RateLimiterMemory } from 'rate-limiter-flexible';

const rateLimiter = new RateLimiterMemory({
  points: 100, // 100 requests
  duration: 60, // per 60 seconds
});

export async function checkRateLimit(clientId: string): Promise<void> {
  try {
    await rateLimiter.consume(clientId);
  } catch {
    throw new Error(`Rate limit exceeded for client ${clientId}`);
  }
}
```

### Audit Logging
```typescript
// repos/mcp/servers/src/filesystem/index.ts
import { emit_event } from './observability.js';

server.registerTool("read_file", schema, async (args) => {
  const clientId = getClientId(); // Extract from MCP context
  await checkRateLimit(clientId);
  
  emit_event("mcp_tool_call", {
    tool: "read_file",
    client_id: clientId,
    path: args.path,
    timestamp: Date.now(),
  });
  
  // ... existing logic
});
```

---

## PHASE 5: OBSERVABILITY (1 week)

### Distributed Tracing
```python
# repos/packages/agent-os/src/agent_os/observability.py
import contextvars
from uuid import uuid4

trace_context = contextvars.ContextVar("trace_context", default=None)

def start_trace(operation: str) -> str:
    trace_id = str(uuid4())
    trace_context.set({
        "trace_id": trace_id,
        "operation": operation,
        "start_time": time.time(),
    })
    return trace_id

def emit_event(event_type: str, data: dict[str, Any]) -> None:
    ctx = trace_context.get()
    event = {
        "event_type": event_type,
        "trace_id": ctx["trace_id"] if ctx else None,
        "timestamp": time.time(),
        "data": data,
    }
    
    trace_file = Path(os.getenv("AGENT_OS_TRACE_FILE", "logs/agent_traces.jsonl"))
    with trace_file.open("a") as f:
        f.write(json.dumps(event) + "\n")
```

---

## TESTING STRATEGY

### Security Tests
```python
# repos/packages/agent-os/tests/test_security.py
def test_no_path_traversal():
    """Ensure MCP filesystem cannot escape allowed dirs."""
    with pytest.raises(ValueError, match="Access denied"):
        validatePath("/allowed/dir/../../etc/passwd")

def test_env_var_whitelist():
    """Ensure only allowed env vars are expanded."""
    router = ModelRouter(repo_root)
    result = router._expand_env_vars("${MALICIOUS_VAR}")
    assert result == "${MALICIOUS_VAR}"  # Not expanded

def test_api_key_not_in_logs(caplog):
    """Ensure secrets are masked in logs."""
    memory = MemoryStore(repo_root)
    memory.operate(MemoryStoreInput(op="write", key="test", payload={"secret": "AQ.123"}))
    assert "AQ.123" not in caplog.text
```

### Integration Tests
```bash
# repos/packages/agent-os/scripts/run_integration_tests.sh
#!/bin/bash
set -e

echo "🔒 Running security tests..."
python -m pytest tests/test_security.py -v

echo "🔄 Testing routing consistency..."
python scripts/routing_consistency_checker.py --strict

echo "📊 Validating trace schema..."
python scripts/trace_validator.py --json --strict

echo "✅ All integration tests passed"
```

---

## ROLLOUT PLAN

### Week 1-2: Security Fixes
- [ ] Rotate all API keys
- [ ] Deploy MCP path validation fix
- [ ] Enable git-secrets pre-commit hook
- [ ] Run security test suite

### Week 3-4: Routing Migration
- [ ] Add deprecation warnings to legacy routing
- [ ] Run migration script on staging
- [ ] Validate v4 routing parity
- [ ] Update documentation

### Week 5: API Versioning
- [ ] Add version fields to all contracts
- [ ] Implement compatibility checks
- [ ] Update swarmctl CLI to handle versions
- [ ] Create migration guide for consumers

### Week 6: Final Hardening
- [ ] Deploy MCP rate limiting
- [ ] Enable distributed tracing
- [ ] Run penetration testing
- [ ] Production deployment

---

## SUCCESS METRICS

| Metric | Baseline | Target | Current |
|--------|----------|--------|---------|
| Security Score | 45/100 | 90/100 | 72/100 |
| API Stability | 0% versioned | 100% versioned | 0% |
| Routing Consistency | 60% | 100% | 60% |
| MCP Auth Coverage | 0% | 100% | 0% |
| Test Coverage | 45% | 80% | 45% |

---

## RISK MITIGATION

### Risk 1: Breaking Changes During Migration
**Mitigation:** 
- Run both v4 and legacy in parallel for 2 weeks
- Feature flag: `ROUTER_MODE=hybrid` (default)
- Automated rollback if error rate > 5%

### Risk 2: Performance Regression
**Mitigation:**
- Benchmark routing latency before/after
- Target: <50ms p99 latency
- Load test with 1000 concurrent requests

### Risk 3: Incomplete Migration
**Mitigation:**
- Automated detection of legacy usage
- Block production deployment if legacy files exist
- Sunset date: 2026-06-01 (hard deadline)

---

## NEXT ACTIONS FOR MASTER PLANNER

1. **Approve emergency security sprint** (3 days)
2. **Assign engineering resources** (2 senior engineers)
3. **Schedule architecture review** (after Phase 2)
4. **Plan external security audit** (after Phase 4)
5. **Create ADR for routing consolidation**

---

**END OF REMEDIATION ROADMAP**
