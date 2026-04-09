# Hermes AI — LightRAG Memory Integration

## Architecture

LightRAG integrates with Hermes AI as two memory layers:

### 1. long_term_memory

Persistent knowledge storage accessible to all Hermes agents.

**Usage:**
```yaml
# In Hermes agent config
memory:
  layers:
    - type: lightrag
      endpoint: stdio://lightrag
      config:
        topK: 5
        minScore: 0.3
        autoQuery: true  # Query before answering
```

**Behavior:**
- Hermes queries LightRAG before generating responses
- Retrieved context is injected into the agent's prompt
- Answers are grounded in retrieved knowledge
- Low-confidence results are flagged

### 2. knowledge_retrieval

On-demand semantic search for agent workflows.

**Usage Pattern:**
```
Agent receives query
  ↓
Query LightRAG (lightrag_query_knowledge)
  ↓
Receive context + answer
  ↓
Combine with agent reasoning
  ↓
Return grounded response
```

## Zera Integration

Zera uses LightRAG in specific modes:

### researcher mode
- Automatically queries LightRAG for context
- Uses debug mode to evaluate source quality
- Synthesizes multiple retrieved viewpoints
- Cites sources in output

### strategist mode
- Queries LightRAG for historical context
- Uses retrieved knowledge to inform strategy
- Cross-references with current state

### muse mode
- LightRAG disabled (creative mode)
- Pure generation without context constraints

## Memory Write-Back

Agents can write new knowledge to LightRAG:

```
Agent discovers/creates knowledge
  ↓
Format as structured document
  ↓
Call lightrag_ingest_documents
  ↓
Knowledge available for future queries
```

**Write Policies:**
- Auto-ingest: C4+ tasks auto-document learnings
- Manual: Agent explicitly calls ingest
- Batch: Periodic bulk ingestion from workflow outputs

## Configuration

```yaml
# configs/orchestrator/hermes_memory.yaml
lightrag:
  enabled: true
  auto_query: true           # Query before answering
  min_confidence: 0.3        # Minimum retrieval score
  fallback_to_general: true  # If no context, use general knowledge
  cache_responses: true      # Cache query results
  max_cache_age: 3600        # 1 hour cache TTL

  write_back:
    enabled: true
    auto_ingest_c4_plus: true
    require_metadata: true
    batch_size: 10
```

## Performance Guarantees

- Query latency: <500ms total (local models)
- Embedding cache: <10ms for cached queries
- Memory usage: <512MB (enforced by config)
- Index rebuild: <5s for <1000 chunks

## Error Handling

| Error | Behavior |
|-------|----------|
| No results | Fall back to general knowledge |
| Low scores (<0.3) | Warn user about confidence |
| Generation timeout | Return raw context only |
| Ingestion failure | Retry 3x, then log error |
