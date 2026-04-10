# Hermes AI — LightRAG Memory Integration
# Version: 2026-04-09
# Integration doc (not source of truth for memory policy).
# Memory policy SoT: configs/global/memory_policy.yaml
# LightRAG MCP config: configs/tooling/mcpServers/lightrag.json

## Architecture

LightRAG integrates with Hermes AI as two memory layers:

### 1. long_term_memory

Persistent knowledge storage accessible to all Hermes agents.

**Agent config pattern:**
```yaml
memory:
  layers:
    - type: lightrag
      endpoint: stdio://lightrag
      config:
        topK: 5
        minScore: 0.3
        autoQuery: true
```

**Behavior:**
- Hermes queries LightRAG before generating responses
- Retrieved context is injected into the agent's prompt
- Answers are grounded in retrieved knowledge
- Low-confidence results (< 0.3) are flagged to user

### 2. knowledge_retrieval

On-demand semantic search for agent workflows.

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

## Zera Mode Behavior

| Mode | LightRAG | Behavior |
|------|----------|----------|
| researcher | enabled | Auto-query, debug mode, cite sources |
| strategist | enabled | Historical context, cross-reference |
| analysis | enabled | Gap detection, compare with current state |
| plan | enabled | Knowledge-seeking queries only |
| love | disabled | Pure personal interaction |
| muse | disabled | Creative mode, no context constraints |

## Memory Write-Back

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

## Configuration Reference

```yaml
# Inline config (not a separate file — embed in agent profile)
lightrag:
  enabled: true
  auto_query: true
  min_confidence: 0.3
  fallback_to_general: true
  cache_responses: true
  max_cache_age: 3600

  write_back:
    enabled: true
    auto_ingest_c4_plus: true
    require_metadata: true
    batch_size: 10
```

## Performance Targets

| Metric | Target |
|--------|--------|
| Query latency | < 500ms (local models) |
| Embedding cache hit | < 10ms |
| Memory usage | < 512MB |
| Index rebuild (< 1000 chunks) | < 5s |

## Error Handling

| Error | Behavior |
|-------|----------|
| No results | Fall back to general knowledge |
| Low scores (< 0.3) | Warn user about confidence |
| Generation timeout | Return raw context only |
| Ingestion failure | Retry 3x, then log error |
| LightRAG unavailable | Degrade gracefully to general knowledge |
