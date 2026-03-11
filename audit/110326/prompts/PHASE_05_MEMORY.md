# PHASE 5: Memory System Implementation

## ROLE
You are a **Cognitive Systems Agent** for `antigravity-core` — a global IDE configuration hub and multi-agent orchestration system located at `~/antigravity-core`.

## MISSION
Deploy a TTL-based working memory layer, BM25 semantic retrieval engine, and context pruning system. The goal is to reduce memory retrieval latency from ~500ms (O(n) scan) to <100ms and limit context to 50 relevant entries per session.

## CONTEXT
- Phase 3 (Architecture) complete: routing consolidated to single `router.yaml`
- Current memory system: `.agent/memory/memory.jsonl` — unbounded JSONL with full linear scan
- **Hardware constraint:** Intel MacBook Pro, 16GB RAM, no GPU
- **Decision:** Use BM25 keyword retrieval (NOT HNSW vector index) because it achieves 80% quality at 10% resource cost

## TASKS

### Task 1: Working Memory Layer
**Create:** `.agent/memory/working_memory.json`

This is a session-scoped memory that auto-clears every 24 hours:
```json
{
  "session_id": "",
  "created_at": "",
  "entries": [],
  "max_entries": 50,
  "ttl_hours": 24
}
```

**Create:** `repos/packages/agent-os/src/agent_os/memory/working_memory.py`
```python
class WorkingMemory:
    """Session-scoped memory with capacity limits and relevance scoring."""

    MAX_ENTRIES = 50
    TTL_HOURS = 24

    def __init__(self, memory_path: Path):
        self.path = memory_path
        self.entries: list[MemoryEntry] = []

    def add(self, entry: MemoryEntry) -> None:
        """Add entry. If at capacity, evict lowest-relevance entry."""
        pass

    def get_relevant(self, query: str, top_k: int = 5) -> list[MemoryEntry]:
        """Return top-k entries by relevance to query."""
        pass

    def clear_expired(self) -> int:
        """Remove entries older than TTL. Return count removed."""
        pass

    def save(self) -> None:
        """Persist to disk."""
        pass

    def load(self) -> None:
        """Load from disk."""
        pass
```

### Task 2: Context Pruning Engine
**Create:** `repos/packages/agent-os/src/agent_os/memory/pruner.py`

```python
from dataclasses import dataclass
from enum import Enum

class RetentionPolicy(Enum):
    PERMANENT = "permanent"        # Never auto-deleted (ki_captures, ADRs)
    LONG_TERM = "long_term"        # 90 days (patterns, retros)
    MEDIUM_TERM = "medium_term"    # 30 days (task traces)
    SHORT_TERM = "short_term"      # 7 days (session data)

@dataclass
class PruningConfig:
    default_ttl_days: int = 30
    half_life_days: int = 7        # For temporal decay scoring
    min_relevance_score: float = 0.3
    archive_before_delete: bool = True
    archive_path: str = ".agent/memory/archive/"

class MemoryPruner:
    """Prunes memory entries based on TTL, relevance decay, and retention policy."""

    def __init__(self, config: PruningConfig):
        self.config = config

    def compute_relevance(self, entry: dict, current_time: float) -> float:
        """
        Score = base_relevance * temporal_decay
        temporal_decay = 0.5 ^ (age_days / half_life_days)
        """
        pass

    def classify_retention(self, entry: dict) -> RetentionPolicy:
        """Determine retention policy based on entry type."""
        type_map = {
            "ki_capture": RetentionPolicy.PERMANENT,
            "adr": RetentionPolicy.PERMANENT,
            "pattern": RetentionPolicy.LONG_TERM,
            "retro": RetentionPolicy.LONG_TERM,
            "task_trace": RetentionPolicy.MEDIUM_TERM,
            "session_data": RetentionPolicy.SHORT_TERM,
        }
        return type_map.get(entry.get("type", ""), RetentionPolicy.MEDIUM_TERM)

    def prune(self, entries: list[dict]) -> tuple[list[dict], list[dict]]:
        """
        Returns (kept_entries, pruned_entries).
        Pruned entries are archived if config.archive_before_delete is True.
        """
        pass

    def archive(self, entries: list[dict]) -> None:
        """Save pruned entries to archive directory."""
        pass
```

### Task 3: BM25 Retrieval Engine
**Create:** `repos/packages/agent-os/src/agent_os/memory/retriever.py`

**IMPORTANT:** Use the `rank-bm25` pure Python package. No heavy ML dependencies.

```python
class BM25Retriever:
    """BM25 keyword-based retrieval for agent memory."""

    def __init__(self, index_path: Path):
        self.index_path = index_path
        self.corpus: list[dict] = []
        self.bm25 = None

    def build_index(self, entries: list[dict], text_fields: list[str] = None) -> None:
        """
        Build BM25 index from memory entries.
        text_fields: which fields to index (default: ["content", "observations"])
        """
        pass

    def retrieve(self, query: str, top_k: int = 5, min_score: float = 0.6) -> list[dict]:
        """
        Retrieve top-k entries matching query.
        Returns entries with added '_score' field.
        """
        pass

    def retrieve_by_topic(self, topic: str, top_k: int = 10) -> list[dict]:
        """Retrieve entries related to a specific topic."""
        pass

    def save_index(self) -> None:
        """Persist BM25 index to disk for faster reload."""
        pass

    def load_index(self) -> bool:
        """Load persisted index. Returns True if loaded, False if needs rebuild."""
        pass
```

### Task 4: Memory Configuration
**Modify:** `configs/orchestrator/router.yaml`

Add memory configuration section:
```yaml
memory:
  working_memory:
    max_entries: 50
    ttl_hours: 24
    path: ".agent/memory/working_memory.json"

  pruning:
    enabled: true
    default_ttl_days: 30
    half_life_days: 7
    min_relevance_score: 0.3
    archive_before_delete: true
    archive_path: ".agent/memory/archive/"

  retrieval:
    engine: "bm25"           # Options: bm25, keyword, disabled
    top_k: 5
    min_score: 0.6
    index_path: ".agent/memory/indexes/"
    auto_rebuild_threshold: 0.20  # Rebuild if >20% entries changed

  feature_flags:
    semantic_enabled: true    # Set to false to disable BM25 and use key-based
    pruning_enabled: true
    working_memory_enabled: true
```

### Task 5: Index Storage
**Create directories:**
```
.agent/memory/indexes/
.agent/memory/archive/
```

**Create:** `.agent/memory/indexes/README.md`
```markdown
# Memory Indexes
Auto-generated indexes for semantic retrieval. Do not edit manually.
- `bm25_index.json` — BM25 keyword index
- `topic_index.json` — Topic-based grouping index
These are rebuilt automatically when >20% of entries change.
```

### Task 6: Integration Module
**Create:** `repos/packages/agent-os/src/agent_os/memory/__init__.py`
```python
from .working_memory import WorkingMemory
from .pruner import MemoryPruner, PruningConfig, RetentionPolicy
from .retriever import BM25Retriever

__all__ = [
    "WorkingMemory",
    "MemoryPruner",
    "PruningConfig",
    "RetentionPolicy",
    "BM25Retriever",
]
```

## OUTPUT
Create `audit/110326/PHASE_05_MEMORY_REPORT.md` with:
- Architecture diagram of the new memory system (Mermaid)
- Performance benchmarks (retrieval latency with 100, 500, 1000 entries)
- Pruning simulation results (how many entries would be pruned from current memory)
- Configuration documentation
- Test results

## TEST VALIDATION

**Create:** `repos/packages/agent-os/tests/test_memory.py`

```python
import pytest
import time

class TestWorkingMemory:
    def test_capacity_limit(self):
        """Adding >50 entries should evict lowest relevance"""
        wm = WorkingMemory(tmp_path / "wm.json")
        for i in range(60):
            wm.add(MemoryEntry(content=f"entry_{i}", relevance=i/60))
        assert len(wm.entries) <= 50

    def test_ttl_expiration(self):
        """Entries older than TTL should be cleared"""
        # Mock time to simulate 25 hours passing
        pass

    def test_persistence(self):
        """Save and load should preserve entries"""
        pass

class TestPruner:
    def test_permanent_entries_never_pruned(self):
        """ki_capture entries should never be pruned regardless of age"""
        pruner = MemoryPruner(PruningConfig())
        entries = [{"type": "ki_capture", "created": "2025-01-01", "content": "important"}]
        kept, pruned = pruner.prune(entries)
        assert len(kept) == 1
        assert len(pruned) == 0

    def test_expired_entries_pruned(self):
        """task_trace entries older than 30 days should be pruned"""
        pass

    def test_archive_before_delete(self):
        """Pruned entries should be saved to archive directory"""
        pass

    def test_temporal_decay_scoring(self):
        """Older entries should have lower relevance scores"""
        pass

class TestBM25Retriever:
    def test_basic_retrieval(self):
        """Query should return relevant entries"""
        retriever = BM25Retriever(tmp_path / "idx")
        entries = [
            {"content": "routing configuration for model selection"},
            {"content": "memory pruning and TTL settings"},
            {"content": "security hardening with path validation"},
        ]
        retriever.build_index(entries)
        results = retriever.retrieve("routing model", top_k=2)
        assert len(results) > 0
        assert "routing" in results[0]["content"]

    def test_retrieval_latency(self):
        """Retrieval should complete in <100ms for 1000 entries"""
        retriever = BM25Retriever(tmp_path / "idx")
        entries = [{"content": f"test entry number {i} about topic {i%10}"} for i in range(1000)]
        retriever.build_index(entries)
        start = time.perf_counter()
        retriever.retrieve("topic 5", top_k=5)
        elapsed_ms = (time.perf_counter() - start) * 1000
        assert elapsed_ms < 100, f"Retrieval took {elapsed_ms}ms, exceeds 100ms target"

    def test_min_score_filtering(self):
        """Results below min_score should be excluded"""
        pass

    def test_index_persistence(self):
        """Index should save and reload correctly"""
        pass
```

## CONSTRAINTS
- **NO heavy ML dependencies** (no torch, no transformers, no sentence-transformers)
- Use `rank-bm25` pure Python package only (pip install rank-bm25)
- Memory entries with type `ki_capture` or `adr` must NEVER be auto-deleted
- Always archive before deleting (safety net)
- Do NOT modify existing memory files — only add new capabilities alongside
- Do NOT modify routing logic or MCP servers

## ROLLBACK PLAN
```bash
# Disable semantic retrieval
# In configs/orchestrator/router.yaml, set:
# memory.feature_flags.semantic_enabled: false

# Remove new memory modules (existing memory.jsonl unaffected)
rm -rf repos/packages/agent-os/src/agent_os/memory/
rm -rf .agent/memory/indexes/
rm -rf .agent/memory/archive/
rm .agent/memory/working_memory.json

# Revert router.yaml memory section
git checkout HEAD -- configs/orchestrator/router.yaml
```

## SUCCESS CRITERIA
- [ ] Working memory enforces 50-entry limit (test proves it)
- [ ] Pruner preserves permanent entries (test proves it)
- [ ] BM25 retrieval latency <100ms for 1000 entries (test proves it)
- [ ] `rank-bm25` is the only new dependency
- [ ] Feature flags allow full disable of new capabilities
- [ ] `audit/110326/PHASE_05_MEMORY_REPORT.md` includes benchmarks
