---
type: project
status: active
created: 2026-04-10
updated: 2026-04-10
project: obsidian-memory-bank
tier: C3
tags: [project, memory, obsidian, vault]
related: [antigravity-core, hermes]
---

# Project: Obsidian Memory Bank

## Current State

**Status:** active — deployed, pending plugin install
**Stage:** phase 1 complete (vault + disk bridge), phase 2 pending (semantic layer)
**Last worked:** 2026-04-10

## Objective

Deploy Obsidian as the canonical long-term memory layer for the Antigravity agent. Replace ad-hoc memory.jsonl-only storage with a structured, human-readable, semantically searchable vault.

## Architecture / Approach

Three-layer memory:
1. **Hot working memory** — `.agent/memory/memory.jsonl` (BM25, TTL 24h, last 50 entries)
2. **Cold durable memory** — `~/antigravity-vault/` (this vault, permanent, markdown)
3. **Semantic retrieval** — Smart Connections MCP (phase 2, pending plugin install)

MCP servers (defined in `configs/tooling/mcp_profiles.json`):
- `obsidian-disk` — headless disk access, always available
- `obsidian-semantic` — semantic search, requires Smart Connections plugin
- `obsidian-memory` — agent write-back as markdown with wikilinks

Vault path: `~/antigravity-vault`

## Phase Status

- [x] Phase 1: Vault setup + disk bridge — DONE
- [x] Phase 1: docs/ → vault/knowledge/ sync — DONE
- [x] Phase 1: 9-folder agent memory structure — DONE
- [x] Phase 1: System rules, templates, seed notes — DONE
- [ ] Phase 2: Install Smart Connections plugin in Obsidian
- [ ] Phase 2: Set `SMART_CONNECTIONS_MCP_PATH` env var
- [ ] Phase 2: Update `router.yaml` hybrid retrieval config
- [ ] Phase 3: Agent write-back via `obsidian-memory` MCP
- [ ] Fix: Update `VAULT_PATH` in `.env` to `~/antigravity-vault`

## Decisions

- [[03_Decisions/2026-04-10_obsidian-memory-bank-adoption]]

## Sessions

- [[04_Sessions/2026-04-10_obsidian-memory-bank-install]]

## Related

- [[knowledge/adr/ADR-002_bm25_over_hnsw]]
- [[02_Knowledge/memory-architecture]]
- [[knowledge/ki/LIGHTRAG_INTEGRATION]]
