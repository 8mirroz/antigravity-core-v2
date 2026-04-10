---
type: map
created: 2026-04-10
updated: 2026-04-10
tags: [map, memory, flow]
---

# Map: Memory Flow

How information enters, moves through, and exits the agent memory system.

```
TASK STARTS
    │
    ▼
READ PHASE
  Agent reads AGENT_INDEX → project note → recent decisions → session notes
  (via obsidian-disk MCP or direct file read)
    │
    ▼
WORK PHASE
  Agent works. Findings accumulate in context window.
  Hot memory: memory.jsonl (BM25, TTL 24h)
    │
    ▼
WRITE PHASE (C3+ tasks)
  Agent distills findings → writes to vault via obsidian-memory MCP
  ├── Session outcome → 04_Sessions/YYYY-MM-DD-<slug>.md
  ├── Decision made  → 03_Decisions/YYYY-MM-DD-<slug>.md
  ├── Pattern found  → memory/patterns/P-<NAME>.md
  └── Project update → 01_Projects/<project>.md (in-place)
    │
    ▼
SYNC (scheduled / post-task)
  bash scripts/obsidian/sync_vault.sh
  docs/ki/ → knowledge/ki/
  docs/adr/ → knowledge/adr/
  docs/guides/ → knowledge/guides/
    │
    ▼
PRUNE (memory.jsonl TTL)
  Entries older than 24h or beyond top-50 → export to memory/archive/
  (configured in configs/tooling/memory_write_policy.yaml)
```

## MCP Server Roles in Flow

| Phase | Server | Operation |
|-------|--------|-----------|
| Read | `obsidian-disk` | Read vault notes |
| Read | `obsidian-semantic` | Semantic search (phase 2) |
| Write | `obsidian-memory` | Write session/decision/pattern notes |
| Sync | `sync_vault.sh` | Rsync docs → knowledge/ |

## Key Invariants

- `memory.jsonl` is ephemeral — never treat it as durable memory
- Vault notes are permanent — never delete without archiving
- `knowledge/` is read-only in the vault — edit source in `docs/`
- All write-back must follow [[99_System/DISTILLATION_POLICY]]
