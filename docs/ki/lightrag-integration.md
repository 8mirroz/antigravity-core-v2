# LightRAG Integration Guide

## Quick Start

```bash
# Install and build
make lightrag-install
make lightrag-build

# Ingest knowledge
make lightrag-ingest TEXT="Your knowledge here"

# Query
make lightrag-query Q="Your question"

# With debug output
make lightrag-query Q="How does routing work?" DEBUG=1
```

## Architecture

```
┌─────────────────────────────────────────────────────────┐
│                    LightRAG System                       │
├─────────────────────────────────────────────────────────┤
│  CLI Tools          MCP Server          Agent Skills    │
│  ingest/query  ←→  4 Tools         ←→  lightrag-query  │
├─────────────────────────────────────────────────────────┤
│                    Pipeline Layer                        │
│  ingest() ─→ chunk ─→ embed ─→ store ─→ index          │
│  query()  ─→ embed ─→ retrieve ─→ generate ─→ answer   │
├─────────────────────────────────────────────────────────┤
│  Chunking │ Embeddings │  Storage  │ Retrieval │ Gen    │
│  semantic │ local/API │ JSONL/SQL │ cosine    │ LLM    │
│  + overlap│ + cache   │ + keyword │ + hybrid  │ multi  │
└─────────────────────────────────────────────────────────┘
```

## For Hermes AI

LightRAG provides two memory layers:

### 1. long_term_memory
Auto-query before answering. Configure in Hermes config:
```yaml
memory:
  layers:
    - type: lightrag
      autoQuery: true
      minConfidence: 0.3
```

### 2. knowledge_retrieval
On-demand via MCP tool `lightrag_query_knowledge`.

## For Zera

Zera integrates LightRAG in:
- **researcher mode**: Auto-query with debug, cite sources
- **strategist mode**: Historical context lookup
- **plan mode**: Knowledge-grounded planning

Commands:
- `/research <topic>` — Deep research with LightRAG
- `/context <topic>` — Quick context lookup
- `/learn <content>` — Ingest new knowledge
- `/knowledge-stats` — Index statistics

## MCP Tools

| Tool | Description |
|------|-------------|
| `lightrag_ingest_documents` | Add documents to knowledge base |
| `lightrag_query_knowledge` | Query with AI-generated answer |
| `lightrag_rebuild_index` | Rebuild in-memory index from storage |
| `lightrag_stats` | Get knowledge base statistics |

## Performance

| Metric | Target | Actual |
|--------|--------|--------|
| Embedding (cached) | <10ms | ~1ms ✅ |
| Retrieval | <50ms | <1ms ✅ |
| Full query (local LLM) | <500ms | varies by LLM |
| Ingestion | <100ms/doc | ~4ms/doc ✅ |

## Configuration

Environment variables:
```bash
LIGHTRAG_DATA_DIR=./data           # Storage location
LIGHTRAG_DEBUG=false               # Debug output
LIGHTRAG_TOP_K=5                   # Results count
LIGHTRAG_EMBEDDING_PROVIDER=local  # local|openai|gemini
LIGHTRAG_GENERATOR_PROVIDER=ollama # ollama|openai|gemini|qwen
LIGHTRAG_GENERATOR_MODEL=qwen2.5-coder:7b
LIGHTRAG_API_KEY=                  # For API providers
LIGHTRAG_ENDPOINT=                 # Custom endpoint
```

## File Structure

```
repos/mcp/lightrag/
├── src/
│   ├── chunking/        # Semantic + token chunking
│   ├── embeddings/      # Local + API embeddings
│   ├── store/           # JSONL + SQLite storage
│   ├── retrieval/       # Cosine + hybrid retrieval
│   ├── generation/      # Multi-provider LLM generation
│   ├── pipelines/       # Main orchestration pipeline
│   ├── cli/             # CLI commands (ingest, query)
│   ├── tests/           # Evaluation + benchmarks
│   └── utils/           # Logging utility
├── config/              # Default configuration
├── data/                # Runtime data (gitignored)
├── tests/               # Jest unit tests
└── config/*.md          # Integration docs
```

## Makefile Commands

| Command | Description |
|---------|-------------|
| `make lightrag` | Build + test |
| `make lightrag-build` | TypeScript compilation |
| `make lightrag-test` | Run Jest tests |
| `make lightrag-eval` | Run evaluation suite |
| `make lightrag-bench` | Run benchmarks |
| `make lightrag-ingest FILE=x` | Ingest file |
| `make lightrag-query Q="x"` | Query knowledge |

## Scaling Path

Current: JSONL + in-memory (good for <10K chunks)
Next step: SQLite adapter (included, just switch config)
Future: LanceDB/Chroma adapter for production scale

To switch to SQLite:
```json
{
  "storage": {
    "backend": "sqlite"
  }
}
```
