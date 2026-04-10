# Memory Architecture Implementation Specification
**Priority:** 1 (Critical)  
**Effort:** 3-5 days  
**Owner:** Agent OS Team  
**Status:** Draft for Review

---

## Overview

This specification addresses the memory architecture deficiencies identified in the Cognitive Architecture Analysis (2026-03-11). The goal is to implement a scalable, efficient memory system that prevents context pollution and enables semantic retrieval.

---

## 1. Working Memory Layer

### 1.1 Architecture

```
.agent/memory/
├── working_memory.json       # Current session (auto-cleared)
├── long_term_memory.jsonl    # Persistent with indexing
├── archive/                  # Aged entries (compressed, >30 days)
└── indexes/
    ├── semantic_index.json   # Vector embeddings
    ├── temporal_index.json   # Time-decay weights
    └── topic_index.json      # Domain classification
```

### 1.2 Working Memory Schema

```json
{
  "session_id": "uuid-v4",
  "created_at": "ISO-8601",
  "expires_at": "ISO-8601 (+24h)",
  "entries": [
    {
      "id": "string",
      "timestamp": "ISO-8601",
      "type": "task|decision|context|artifact",
      "relevance_score": 1.0,
      "content": {}
    }
  ],
  "metadata": {
    "task_id": "string",
    "domain": "string",
    "agent_roles": ["string"]
  }
}
```

### 1.3 Auto-Clear Policy

```yaml
working_memory:
  ttl_hours: 24
  max_entries: 50
  auto_archive:
    enabled: true
    archive_path: ".agent/memory/archive/{{session_id}}.json"
    trigger: "session_end OR ttl_expired"
```

---

## 2. Context Pruning System

### 2.1 TTL-Based Expiration

```yaml
# Add to .agent/config/model_router.yaml
memory_management:
  ttl_days: 30
  auto_archive_path: ".agent/memory/archive/"
  compression: "gzip"
  
  # Retention rules by entry type
  retention:
    task_traces: 30 days
    repo_aliases: 90 days
    agent_registration: 365 days
    ki_captures: permanent
    ralph_failures: 60 days
```

### 2.2 Relevance Scoring Algorithm

```python
class MemoryRelevanceScorer:
    """
    Calculate relevance score for memory entries.
    Score range: 0.0 (irrelevant) to 1.0 (highly relevant)
    """
    
    def calculate_score(self, entry: dict, query: str, context: dict) -> float:
        scores = {
            'temporal': self._temporal_decay(entry),      # 0.3 weight
            'semantic': self._semantic_similarity(entry, query),  # 0.4 weight
            'task_match': self._task_type_match(entry, context),  # 0.2 weight
            'frequency': self._usage_frequency(entry),    # 0.1 weight
        }
        
        weights = {
            'temporal': 0.3,
            'semantic': 0.4,
            'task_match': 0.2,
            'frequency': 0.1
        }
        
        return sum(scores[k] * weights[k] for k in scores)
    
    def _temporal_decay(self, entry: dict) -> float:
        """Exponential decay based on age."""
        from datetime import datetime, timezone
        
        created = datetime.fromisoformat(entry['created_at'])
        now = datetime.now(timezone.utc)
        age_days = (now - created).days
        
        # Half-life: 7 days
        half_life = 7
        return 0.5 ** (age_days / half_life)
    
    def _semantic_similarity(self, entry: dict, query: str) -> float:
        """Cosine similarity between entry and query embeddings."""
        # Use lightweight embedding model (e.g., all-MiniLM-L6-v2)
        entry_embedding = self._embed(entry['content'])
        query_embedding = self._embed(query)
        
        return cosine_similarity(entry_embedding, query_embedding)
    
    def _task_type_match(self, entry: dict, context: dict) -> float:
        """Boost score if entry matches current task type."""
        entry_type = entry.get('metadata', {}).get('task_type')
        current_type = context.get('task_type')
        
        return 1.0 if entry_type == current_type else 0.5
    
    def _usage_frequency(self, entry: dict) -> float:
        """Boost score for frequently accessed entries."""
        access_count = entry.get('metadata', {}).get('access_count', 0)
        # Logarithmic scaling, max boost at 10+ accesses
        return min(1.0, access_count / 10)
```

### 2.3 Pruning Workflow

```yaml
# .agent/workflows/memory-prune.md
---
description: Automatic memory cleanup and archival
trigger: "session_end OR scheduled(daily)"
---

# Memory Prune Workflow

## Steps

### 1. Load Memory State
- Read `.agent/memory/long_term_memory.jsonl`
- Load index files

### 2. Calculate Relevance Scores
- For each entry, calculate:
  - Temporal decay score
  - Semantic relevance (if query context available)
  - Task-type match score

### 3. Apply Retention Rules
```python
for entry in entries:
    if entry['type'] == 'ki_capture':
        keep(entry)  # Permanent
    elif entry['age_days'] > retention[entry['type']]:
        archive(entry)
    elif entry['relevance_score'] < 0.3:
        archive(entry)
    else:
        keep(entry)
```

### 4. Compact Index Files
- Remove references to archived entries
- Rebuild semantic index if >20% entries removed

### 5. Report
- Entries archived: N
- Space reclaimed: X KB
- Index size: Y KB
```

---

## 3. Semantic Retrieval System

### 3.1 Embedding Strategy

```yaml
embedding_config:
  model: "sentence-transformers/all-MiniLM-L6-v2"
  dimension: 384
  batch_size: 32
  update_strategy: "incremental"  # Add new embeddings on write
  
  # Lightweight alternative (no external deps)
  fallback:
    method: "bm25"
    index_path: ".agent/memory/indexes/bm25_index.json"
```

### 3.2 Retrieval API

```python
class MemoryRetriever:
    """
    Semantic retrieval with hybrid search capabilities.
    """
    
    def __init__(self, config: dict):
        self.config = config
        self.index = self._load_index()
        self.scorer = MemoryRelevanceScorer()
    
    def retrieve_relevant(
        self,
        query: str,
        top_k: int = 5,
        filters: dict = None,
        min_score: float = 0.6
    ) -> list[dict]:
        """
        Retrieve top-k relevant memory entries.
        
        Args:
            query: Search query (natural language)
            top_k: Maximum results to return
            filters: Optional filters (type, domain, date_range)
            min_score: Minimum relevance threshold
        
        Returns:
            List of relevant memory entries
        """
        # 1. Load all entries (or filtered subset)
        entries = self._load_entries(filters)
        
        # 2. Score each entry
        scored_entries = []
        for entry in entries:
            score = self.scorer.calculate_score(entry, query, filters or {})
            if score >= min_score:
                scored_entries.append((score, entry))
        
        # 3. Sort by score (descending)
        scored_entries.sort(key=lambda x: x[0], reverse=True)
        
        # 4. Return top-k with scores
        return [
            {'entry': e, 'score': s, 'key': e.get('key')}
            for s, e in scored_entries[:top_k]
        ]
    
    def retrieve_by_key(self, key: str) -> dict | None:
        """Direct key-based lookup (existing behavior)."""
        return self.index.get(key)
    
    def retrieve_by_topic(self, topic: str, top_k: int = 10) -> list[dict]:
        """Retrieve entries by topic/domain classification."""
        return [
            e for e in self._load_entries()
            if e.get('metadata', {}).get('domain') == topic
        ][:top_k]
```

### 3.3 Index Structure

```json
{
  "version": "1.0",
  "updated_at": "ISO-8601",
  "entries": {
    "key-1": {
      "path": "long_term_memory.jsonl:line-42",
      "embedding": [0.12, -0.45, ...],  // 384-dim vector
      "topics": ["routing", "memory"],
      "created_at": "ISO-8601",
      "access_count": 5
    }
  },
  "topic_index": {
    "routing": ["key-1", "key-5", "key-12"],
    "memory": ["key-1", "key-3"],
    "design-system": ["key-7", "key-9"]
  }
}
```

---

## 4. Migration Plan

### Phase 1: Infrastructure (Day 1-2)

```bash
# Create new directory structure
mkdir -p .agent/memory/{archive,indexes}

# Create working_memory.json
cat > .agent/memory/working_memory.json << 'EOF'
{
  "session_id": "$(uuidgen)",
  "created_at": "$(date -u +%Y-%m-%dT%H:%M:%SZ)",
  "entries": []
}
EOF

# Create index files
cat > .agent/memory/indexes/topic_index.json << 'EOF'
{"version": "1.0", "entries": {}, "topic_index": {}}
EOF
```

### Phase 2: Implement Retriever (Day 2-3)

```python
# repos/packages/agent-os/src/agent_os/memory/retriever.py
# (Implementation as specified in Section 3.2)
```

### Phase 3: Update Workflows (Day 3-4)

Update workflow files to use new retrieval API:

```yaml
# Example: Update triage workflow
# Old: Linear scan of memory.jsonl
# New: Semantic retrieval

triage:
  context_loading:
    method: "semantic_retrieval"
    query: "{{task_description}}"
    top_k: 5
    min_score: 0.6
```

### Phase 4: Validation (Day 4-5)

```python
# Validation tests
def test_memory_pruning():
    # Create test entries with varying ages
    # Run pruning workflow
    # Verify old entries archived, new entries kept
    pass

def test_semantic_retrieval():
    # Index test entries
    # Query with natural language
    # Verify relevant entries returned with correct scores
    pass

def test_working_memory_lifecycle():
    # Create session
    # Add entries
    # Simulate session end
    # Verify archive created, working memory cleared
    pass
```

---

## 5. Configuration Changes

### 5.1 Update `model_router.yaml`

```yaml
# Add to .agent/config/model_router.yaml
memory:
  working:
    ttl_hours: 24
    max_entries: 50
    auto_archive: true
    
  long_term:
    ttl_days: 30
    archive_path: ".agent/memory/archive/"
    compression: "gzip"
    
  retrieval:
    default_top_k: 5
    min_relevance_score: 0.6
    semantic_enabled: true
    embedding_model: "sentence-transformers/all-MiniLM-L6-v2"
    
  retention:
    task_traces: 30
    repo_aliases: 90
    agent_registration: 365
    ki_captures: permanent
    ralph_failures: 60
```

### 5.2 Update `mcp_profiles.json`

```json
{
  "memory": {
    "tools": [
      {
        "name": "memory_retrieve",
        "description": "Retrieve relevant memory entries by semantic search",
        "parameters": {
          "query": {"type": "string", "required": true},
          "top_k": {"type": "integer", "default": 5},
          "min_score": {"type": "number", "default": 0.6}
        }
      },
      {
        "name": "memory_prune",
        "description": "Archive old/irrelevant memory entries",
        "parameters": {
          "dry_run": {"type": "boolean", "default": false}
        }
      }
    ]
  }
}
```

---

## 6. Success Metrics

| Metric | Baseline | Target | Measurement |
|--------|----------|--------|-------------|
| Context size (avg session) | 116 entries | <50 entries | Count active entries |
| Retrieval latency | O(n) scan | <100ms | Time to retrieve top-5 |
| Token waste | 15-25% | <5% | Compare loaded vs used tokens |
| Relevant context ratio | ~60% | >85% | User/agent feedback |

---

## 7. Rollback Plan

If issues occur:

```bash
# 1. Disable semantic retrieval
# Edit .agent/config/model_router.yaml
memory:
  retrieval:
    semantic_enabled: false  # Fallback to key-based lookup

# 2. Restore from archive
cp .agent/memory/archive/long_term_memory.jsonl.backup \
   .agent/memory/long_term_memory.jsonl

# 3. Clear working memory
rm .agent/memory/working_memory.json
```

---

## 8. Dependencies

| Dependency | Version | Purpose |
|------------|---------|---------|
| `sentence-transformers` | 2.2+ | Semantic embeddings |
| `numpy` | 1.24+ | Vector operations |
| `scikit-learn` | 1.3+ | Cosine similarity |

**Fallback (no external deps):**
- BM25 keyword search
- Temporal decay only

---

**Reviewers:** Agent OS Team, Architecture Council  
**Approval Required:** Before implementation  
**Next Step:** Master Planner review and task decomposition
