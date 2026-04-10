---
type: knowledge
status: validated
created: 2026-04-10
updated: 2026-04-10
tags: [memory, architecture, obsidian, bm25, lightrag]
related: [obsidian-memory-bank, antigravity-core]
---

# Memory Architecture — Antigravity Agent

## Summary

The agent uses a three-layer memory system: hot working memory (BM25/JSONL), cold durable memory (Obsidian vault/Markdown), and semantic retrieval (Smart Connections embeddings, phase 2). Each layer has a distinct role and TTL model.

## Insight

Do not conflate working memory with durable memory. `memory.jsonl` is a fast, ephemeral index for the current session. The vault is the permanent record. Writing everything to JSONL and nothing to the vault means the agent loses context across sessions.

## Architecture

```
Hot (session-scoped)
  .agent/memory/memory.jsonl
  └── BM25 index, TTL 24h, last 50 entries, fast retrieval

Cold (permanent)
  ~/antigravity-vault/
  ├── 01_Projects/     ← project state
  ├── 03_Decisions/    ← architectural decisions
  ├── 04_Sessions/     ← session summaries (C3+)
  ├── 02_Knowledge/    ← distilled knowledge
  └── memory/          ← agent write-back (patterns, decisions, sessions)

Semantic (phase 2)
  Smart Connections MCP → embeddings over vault
  └── Hybrid: BM25 (0.4) + semantic (0.6), top_k=8
```

## MCP Access Layer

| Server | Purpose | Availability |
|--------|---------|-------------|
| `obsidian-disk` | Read/write vault files, headless | Always (no plugin needed) |
| `obsidian-semantic` | Semantic search via embeddings | Requires Smart Connections plugin |
| `obsidian-memory` | Agent write-back as markdown | Always (npx) |

All three are defined in `configs/tooling/mcp_profiles.json` and active in `research`, `knowledge`, `architect`, `swarm` profiles.

## Applicability

- Use this architecture for all C3+ tasks that need cross-session context
- Use `obsidian-disk` for reading vault notes in any task
- Use `obsidian-memory` for writing session outcomes after C3+ tasks

## Caveats

- `VAULT_PATH` env var must be set to `~/antigravity-vault` — currently wrong in `.env`
- Semantic search requires Obsidian running with Smart Connections plugin
- Write-back quality depends on agent following [[99_System/DISTILLATION_POLICY]]

## Evidence / Source

- [[03_Decisions/2026-04-10_obsidian-memory-bank-adoption]]
- [[knowledge/adr/ADR-002_bm25_over_hnsw]]
- `docs/plans/2026-obsidian-integration-plan.md`

## Last Reviewed

2026-04-10 — accurate as of vault deployment
