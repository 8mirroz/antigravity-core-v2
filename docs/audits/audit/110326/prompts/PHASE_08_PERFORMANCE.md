# PHASE 8: Performance Optimization

## ROLE
You are a **Performance Engineer Agent** for `antigravity-core` — a global IDE configuration hub and multi-agent orchestration system located at `~/antigravity-core`.

## MISSION
Optimize routing latency to <50ms p99, consolidate over-engineered components, and deploy observability for token and cost tracking per session.

## CONTEXT
- Phase 3 (Architecture) complete: routing consolidated to `router.yaml`, aliases ≤12
- Phase 5 (Memory) complete: BM25 retrieval <100ms
- Phase 6 (Workflows) complete: compressed templates deployed

Audit findings:
- **OVER-001:** 3 routing adapter classes (ModelRouter → EggentRouterAdapter → EggentEscalationEngine) instead of 1 unified router
- **OVER-002:** Multiple redundant memory backends
- **OVER-003:** "Anti-chaos" rules duplicated in 5 different locations
- Token tracking: no session-level cost visibility

## TASKS

### Task 1: Benchmark Current Routing Latency
Before any changes, measure the baseline:
```python
import time
from pathlib import Path

# Load and benchmark current router
# Measure: time to route 100 requests for all T1-T7 × C1-C5 combos
# Record: p50, p95, p99 latency in milliseconds
```
Save results to `audit/110326/routing_benchmark_before.json`.

### Task 2: Consolidate Routing Classes
**File:** `repos/packages/agent-os/src/agent_os/model_router.py`

Analyze the current class hierarchy:
1. Find `ModelRouter` class — understand its API
2. Find `EggentRouterAdapter` (if exists) — understand what it adds
3. Find `EggentEscalationEngine` (if exists) — understand escalation logic

**Goal:** Merge into a single `UnifiedRouter` class:
```python
class UnifiedRouter:
    """Single routing class replacing ModelRouter + adapters.

    Reads from configs/orchestrator/router.yaml (sole source of truth).
    Max 200 lines of code.
    """

    def __init__(self, repo_root: Path):
        self.config = self._load_config(repo_root)
        self.models = self._load_models(repo_root)

    def route(self, task_type: str, complexity: str, context: dict = None) -> RouteResult:
        """
        Route a task to the appropriate model.
        Returns model alias and fallback chain.
        """
        pass

    def escalate(self, current_tier: str, reason: str) -> RouteResult:
        """
        Escalate to next tier after failure.
        Max 2 escalation steps.
        """
        pass

    def _load_config(self, repo_root: Path) -> dict:
        """Load router.yaml with deprecation warnings for legacy files."""
        pass

    def _load_models(self, repo_root: Path) -> dict:
        """Load models.yaml aliases."""
        pass
```

**Rules:**
- Preserve the existing public API (method signatures) if any callers depend on it
- Add a compatibility shim if `ModelRouter` was imported elsewhere:
  ```python
  # Backward compatibility
  ModelRouter = UnifiedRouter  # Alias for existing imports
  ```
- Total `UnifiedRouter` code should be <200 lines

### Task 3: Benchmark After Optimization
After consolidation, run the same benchmark:
```python
# Same test: 100 requests for all T1-T7 × C1-C5 combos
# Record: p50, p95, p99 latency
```
Save results to `audit/110326/routing_benchmark_after.json`.

Target: p99 < 50ms.

### Task 4: Observability Module
**Create:** `repos/packages/agent-os/src/agent_os/observability.py`

```python
import json
import time
from pathlib import Path
from dataclasses import dataclass, field, asdict
from datetime import datetime

@dataclass
class SessionTrace:
    trace_id: str
    start_time: str = field(default_factory=lambda: datetime.utcnow().isoformat())
    task_type: str = ""
    complexity: str = ""
    model_used: str = ""
    tokens_input: int = 0
    tokens_output: int = 0
    tool_calls: int = 0
    duration_ms: float = 0
    cost_usd: float = 0.0
    outcome: str = ""  # success | error | escalated

class TraceEmitter:
    """Lightweight session tracing. Writes to logs/agent_traces.jsonl."""

    def __init__(self, log_dir: Path = Path("logs")):
        self.log_dir = log_dir
        self.log_dir.mkdir(exist_ok=True)
        self.log_file = self.log_dir / "agent_traces.jsonl"

    def emit(self, trace: SessionTrace) -> None:
        """Append trace to log file."""
        with open(self.log_file, "a") as f:
            f.write(json.dumps(asdict(trace)) + "\n")

    def summary(self, last_n: int = 10) -> dict:
        """Return summary of last N sessions."""
        traces = []
        if self.log_file.exists():
            for line in self.log_file.read_text().strip().split("\n")[-last_n:]:
                traces.append(json.loads(line))
        return {
            "sessions": len(traces),
            "total_tokens": sum(t.get("tokens_input", 0) + t.get("tokens_output", 0) for t in traces),
            "total_cost_usd": sum(t.get("cost_usd", 0) for t in traces),
            "avg_duration_ms": sum(t.get("duration_ms", 0) for t in traces) / max(len(traces), 1),
        }
```

### Task 5: Simplify Over-Engineered Components

**OVER-003: Anti-chaos rules duplication**
Search for "anti-chaos" or duplicate rule blocks across:
- `configs/rules/*.md`
- `.agent/skills/*/SKILL.md`
- Workflow files

Consolidate into a single reference:
- Create `configs/rules/ANTI_CHAOS.md` (if doesn't exist) as the canonical source
- Replace all duplicates with a reference: `See: configs/rules/ANTI_CHAOS.md`

**Remove dead code:**
- Search for any adapter/wrapper classes that are no longer used after Task 2
- Search for any imports of removed classes
- Remove safely (with backward compat alias)

### Task 6: Token Savings Validation
Run actual measurement of token savings from Phase 6 compressed templates:
```bash
# Original word counts (from backup)
wc -w .agent/workflows.backup_*/*.md | tail -1

# Current word counts
wc -w .agent/workflows/*.md | tail -1

# Compressed templates
wc -w .agent/templates/compressed/*.md | tail -1

# Calculate percentage reduction
```

Document actual vs projected savings (projected was 64%).

## OUTPUT
Create `audit/110326/PHASE_08_PERFORMANCE_REPORT.md` with:
- Routing latency: before vs after (p50, p95, p99)
- Code reduction: lines removed, classes consolidated
- Token savings: actual vs projected
- Anti-chaos deduplication results
- Observability module documentation

## TEST VALIDATION

```python
# Test 1: Routing latency benchmark
def test_routing_latency():
    import time
    router = UnifiedRouter(Path("."))
    latencies = []
    for _ in range(100):
        start = time.perf_counter()
        router.route("T3", "C2")
        latencies.append((time.perf_counter() - start) * 1000)
    latencies.sort()
    p99 = latencies[98]  # 99th percentile
    assert p99 < 50, f"p99 latency {p99:.1f}ms exceeds 50ms target"

# Test 2: UnifiedRouter backward compatibility
def test_backward_compat():
    from agent_os.model_router import ModelRouter
    # Should work (ModelRouter is alias for UnifiedRouter)
    router = ModelRouter(Path("."))
    result = router.route("T3", "C2")
    assert result.model is not None

# Test 3: UnifiedRouter code size
def test_code_size():
    import inspect
    from agent_os.model_router import UnifiedRouter
    source = inspect.getsource(UnifiedRouter)
    line_count = len(source.strip().split('\n'))
    assert line_count < 200, f"UnifiedRouter is {line_count} lines, target <200"

# Test 4: Trace emitter
def test_trace_emitter(tmp_path):
    emitter = TraceEmitter(log_dir=tmp_path)
    trace = SessionTrace(trace_id="test-001", tokens_input=100, tokens_output=50)
    emitter.emit(trace)
    assert (tmp_path / "agent_traces.jsonl").exists()
    summary = emitter.summary()
    assert summary["total_tokens"] == 150

# Test 5: No duplicate anti-chaos blocks
def test_no_duplicate_anti_chaos():
    import subprocess
    result = subprocess.run(
        ["grep", "-rl", "anti.chaos", "configs/rules/", ".agent/skills/", ".agent/workflows/"],
        capture_output=True, text=True
    )
    files = [f for f in result.stdout.strip().split('\n') if f and 'ANTI_CHAOS.md' not in f]
    # Files should only contain references, not full rule blocks
```

## CONSTRAINTS
- Do NOT modify memory system (Phase 5 done)
- Do NOT modify MCP servers (Phase 4 done)
- Do NOT modify role contracts or completion gates (Phase 6 done)
- Preserve backward compatibility with `ModelRouter` name
- Keep total `UnifiedRouter` under 200 lines

## ROLLBACK PLAN
```bash
# Revert routing changes
git checkout HEAD -- repos/packages/agent-os/src/agent_os/model_router.py

# Remove observability module (no system dependency)
rm repos/packages/agent-os/src/agent_os/observability.py

# Remove trace logs
rm -f logs/agent_traces.jsonl
```

## SUCCESS CRITERIA
- [ ] Routing p99 latency < 50ms (benchmark proves it)
- [ ] `UnifiedRouter` < 200 lines of code
- [ ] `ModelRouter` backward compatibility preserved
- [ ] Observability module deployed and functional
- [ ] Anti-chaos rules deduplicated to single source
- [ ] Token savings documented (actual vs projected)
- [ ] `audit/110326/PHASE_08_PERFORMANCE_REPORT.md` complete with benchmarks
