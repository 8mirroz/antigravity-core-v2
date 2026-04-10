---
type: decision
status: accepted
created: 2026-04-10
project: antigravity-core
tags: [decision, memory, obsidian, architecture]
related: [obsidian-memory-bank, antigravity-core]
---

# Decision: Adopt Obsidian as Canonical Long-Term Memory Layer

**Date:** 2026-04-10
**Status:** accepted

## Context

The agent had two disconnected memory stores:
1. `.agent/memory/memory.jsonl` — flat JSONL, BM25-indexed, no semantic retrieval, TTL-pruned
2. `docs/ki/`, `docs/adr/`, `docs/patterns/` — rich knowledge base, but agent couldn't do semantic retrieval over it

Problems:
- BM25 gives keyword match only — agent misses semantically relevant context
- No write-back: agent doesn't record session outcomes as durable memory
- No human-readable memory layer — operator can't inspect what the agent "knows"
- `VAULT_PATH` in `.env` pointed to `~/Documents/Obsidian Vault` — wrong path, never used

A plan existed (`docs/plans/2026-obsidian-integration-plan.md`) and scripts existed (`scripts/obsidian/`) but were never deployed.

## Decision

Deploy `~/antigravity-vault` as the canonical long-term memory layer. Use plain Markdown files as source of truth. Integrate via three MCP servers: `obsidian-disk` (always-on), `obsidian-semantic` (phase 2), `obsidian-memory` (write-back).

## Rationale

- Plan and scripts already existed — low deployment cost
- Obsidian is local-first, no vendor lock-in, human-readable
- Markdown is portable and inspectable without any tooling
- MCP integration already defined in `mcp_profiles.json`
- Enables future semantic search without changing the memory format

## Alternatives Considered

| Option | Why Rejected |
|--------|-------------|
| Keep BM25-only | No semantic retrieval, no human-readable layer |
| Use LightRAG as primary | Already integrated as secondary layer; not human-readable |
| Use a database (SQLite, etc.) | Vendor-specific, not inspectable, breaks portability |
| Use `~/Documents/Obsidian Vault` | Wrong path, not project-scoped, would mix personal notes |

## Consequences

**Positive:**
- Agent has a human-readable, inspectable memory layer
- `docs/ki/` and `docs/adr/` are now accessible via semantic search (phase 2)
- Session outcomes can be written back as durable markdown notes
- Memory survives agent restarts and model changes

**Negative / Trade-offs:**
- Requires `VAULT_PATH` env var to be set correctly everywhere
- Semantic search (phase 2) requires Smart Connections plugin running in Obsidian
- Write-back quality depends on agent discipline (see [[99_System/DISTILLATION_POLICY]])

**Constraints introduced:**
- `VAULT_PATH` must always point to `~/antigravity-vault`
- All durable memory must be written as markdown — no proprietary formats

## Linked Projects

- [[01_Projects/antigravity-core]]
- [[01_Projects/obsidian-memory-bank]]

## Follow-up Actions

- [ ] Fix `VAULT_PATH` in `.env` → `~/antigravity-vault`
- [ ] Install Smart Connections, Templater, Dataview plugins in Obsidian
- [ ] Set `SMART_CONNECTIONS_MCP_PATH` after plugin install
- [ ] Update `router.yaml` hybrid retrieval config (phase 2)
