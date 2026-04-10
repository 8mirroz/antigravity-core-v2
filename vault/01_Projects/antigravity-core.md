---
type: project
status: active
created: 2026-04-10
updated: 2026-04-10
project: antigravity-core
tier: C4
tags: [project, platform, agent-os]
related: [hermes, zera, obsidian-memory-bank]
---

# Project: Antigravity Core

## Current State

**Status:** active
**Stage:** v4.2 production — ongoing evolution
**Last worked:** 2026-04-10

## Objective

Multi-agent autonomous development platform. Classifies tasks (C1–C5), routes to optimal models, executes via 44 workflows, maintains semantic memory across sessions. Not a framework — a running platform.

## Architecture / Approach

- Router: `configs/orchestrator/router.yaml` v4.2 — source of truth for all routing
- Memory: BM25 (`memory.jsonl`) + LightRAG + Obsidian vault (this system)
- MCP: `configs/tooling/mcp_profiles.json` — obsidian-disk, obsidian-semantic, obsidian-memory
- Skills: 29 published to `.agent/skills/`
- Workflows: 44 definitions in `.agent/workflows/`

Key decisions:
- [[03_Decisions/2026-04-10_obsidian-memory-bank-adoption]]
- [[knowledge/adr/ADR-001_routing_consolidation]]
- [[knowledge/adr/ADR-002_bm25_over_hnsw]]
- [[knowledge/adr/ADR-005_mcp_security]]

## Active Blockers

- [ ] `VAULT_PATH` in `.env` points to `~/Documents/Obsidian Vault` — must be updated to `~/antigravity-vault`
- [ ] Smart Connections plugin not yet installed in Obsidian — semantic search not active
- [ ] `obsidian-semantic` MCP server requires `SMART_CONNECTIONS_MCP_PATH` env var

## Recent Progress

- 2026-04-10: Obsidian memory vault deployed at `~/antigravity-vault`
- 2026-04-09: Hermes profile consolidation completed
- 2026-04-08: Zera governance hardening, self-learning audit
- 2026-03-11: v4.2 routing stabilization, BM25 retrieval tuned

## Next Actions

- [ ] Fix `VAULT_PATH` in `.env` → `~/antigravity-vault`
- [ ] Install Obsidian community plugins: Smart Connections, Templater, Dataview
- [ ] Run `bash scripts/obsidian/sync_vault.sh` on schedule (cron or post-task hook)
- [ ] Set `SMART_CONNECTIONS_MCP_PATH` once plugin is installed

## Sessions

- [[04_Sessions/2026-04-10_obsidian-memory-bank-install]]

## Related

- [[knowledge/ki/AGENT_OS_V2_RU]]
- [[knowledge/ki/HERMES_PROFILE_CONSOLIDATION_2026-04-09]]
- [[02_Knowledge/memory-architecture]]
