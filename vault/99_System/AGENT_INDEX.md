---
type: system
role: agent-entrypoint
updated: 2026-04-10
---

# AGENT INDEX — Read This First

This is the canonical entrypoint for the agent before starting any work session.

---

## Active Projects

| Project | Status | Note |
|---------|--------|------|
| Antigravity Core v4.2 | 🟢 Active | [[01_Projects/antigravity-core]] |
| Hermes Profile System | 🟢 Active | [[01_Projects/hermes]] |
| Zera Self-Evolution | 🟡 Ongoing | [[01_Projects/zera]] |
| Obsidian Memory Bank | ✅ Deployed | [[01_Projects/obsidian-memory-bank]] |

---

## Recent Decisions

- [[03_Decisions/2026-04-10_obsidian-memory-bank-adoption]] — Adopt Obsidian as canonical long-term memory
- [[knowledge/adr/ADR-001_routing_consolidation]] — Routing architecture
- [[knowledge/adr/ADR-002_bm25_over_hnsw]] — Memory retrieval engine
- [[knowledge/adr/ADR-005_mcp_security]] — MCP security standards

---

## High-Value Knowledge Areas

- [[knowledge/ki/AGENT_OS_V2_RU]] — Full platform documentation
- [[knowledge/ki/HERMES_PROFILE_CONSOLIDATION_2026-04-09]] — Hermes current state
- [[knowledge/ki/SELF_LEARNING_STRENGTHS_AUDIT_2026-04-09]] — Self-learning audit
- [[knowledge/ki/LIGHTRAG_INTEGRATION]] — LightRAG memory layer
- [[memory/INDEX]] — Agent memory index (decisions, patterns, sessions)

---

## System Maps

- [[07_Maps/vault-structure]] — Full vault topology
- [[07_Maps/memory-flow]] — How memory flows through the system
- [[99_System/READ_ORDER]] — What to read before starting work
- [[99_System/WRITEBACK_PROTOCOL]] — What to write after finishing work

---

## Critical Rules

- Read [[99_System/MEMORY_RULES]] before writing anything to memory
- Read [[99_System/DISTILLATION_POLICY]] before capturing knowledge
- All new work starts in `sandbox/` — never directly in `repos/`
- Vault path: `~/antigravity-vault` — `VAULT_PATH` must match this
