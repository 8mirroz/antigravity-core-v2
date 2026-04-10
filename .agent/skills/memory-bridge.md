# Memory Bridge Skill

**Category:** Superpower — System Integration  
**Version:** 1.0.0  
**Status:** Active  
**Dependencies:** `@antigravity/memory-bridge`, LightRAG, Design Memory, Obsidian, BM25

---

## When to Activate

Use this skill when:

- Need to search across ALL memory systems simultaneously
- Want to sync design decisions between systems
- Need to export knowledge to Obsidian vault
- Want to ingest knowledge into LightRAG
- Building something and want to check past decisions across all stores

---

## Quick Reference

### Search All Memory Systems

```bash
# Query design memory
bash repos/packages/design-memory/scripts/query_design_memory.sh --search "animated card"

# Query with advice (searches all systems)
bash repos/packages/design-memory/scripts/query_design_memory.sh --advice "animated product card"

# Check memory stats
bash repos/packages/design-memory/scripts/query_design_memory.sh --stats
```

### Sync All Systems

```bash
# Full sync: Design Memory → LightRAG → Obsidian → BM25
bash repos/packages/memory-bridge/scripts/sync_all.sh
```

### Record a Design Decision

```bash
bash repos/packages/design-memory/scripts/record_design_decision.sh \
  --title "Created ComponentName" \
  --artifact ComponentName \
  --type component_creation \
  --tags "tag1 tag2" \
  --lessons "Lesson 1; Lesson 2"
```

---

## Memory System Map

| System | Purpose | Access |
|--------|---------|--------|
| **Design Memory** | Design decisions, patterns, failures | CLI + API |
| **LightRAG** | Semantic knowledge retrieval | MCP Server |
| **BM25 Memory** | Fast lexical search | `.agent/memory/memory.jsonl` |
| **Obsidian** | Human-readable knowledge vault | Filesystem |
| **Visual QA** | Visual quality reports | `repos/packages/visual-qa/` |
| **Design Evolution** | Self-improvement decisions | `repos/packages/design-evolution/` |

---

## Sync Policies

| Source → Target | Trigger | Direction |
|-----------------|---------|-----------|
| Design Memory → LightRAG | On decision record | Push |
| Design Memory → Obsidian | Daily | Push |
| Design Memory → BM25 | On decision record | Push |
| LightRAG → Design Memory | Manual | Pull |
| Obsidian → Design Memory | Manual | Pull |

---

## Related Skills

- `design-system-intelligence.md` — Design system self-learning
- `gsap-animation.md` — GSAP animation patterns
- `lightrag-query.md` — LightRAG knowledge queries

---

*Skill version: 1.0.0 | Last updated: 2026-04-09*
