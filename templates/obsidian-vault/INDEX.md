---
created: 2026-04-08
type: vault-index
version: "1.0"
vault_name: antigravity-core
tags: [index, vault]
---

# 🧠 Antigravity Knowledge Vault

> [!vault] Vault Overview
> **Name:** Antigravity Core
> **Version:** 1.0
> **Created:** 2026-04-08
> **Plugins:** Smart Connections, Templater, Dataview, Calendar
> **MCP Servers:** obsidian-disk, obsidian-semantic, obsidian-memory

## 📁 Quick Navigation

| Section | Purpose | Files |
|---------|---------|-------|
| [[knowledge/design/INDEX\|Design Knowledge]] | Design systems, tokens, decisions | `knowledge/design/` |
| [[knowledge/INDEX\|Knowledge Items]] | Synced docs, ADRs, guides | `knowledge/` |
| [[knowledge/prompt-cases/nano-banana-2/index\|Prompt Cases]] | External visual prompt cases and taxonomies | `knowledge/prompt-cases/` |
| [[memory/INDEX\|Agent Memory]] | Decisions, patterns, sessions | `memory/` |
| [[projects/antigravity-core/status\|Project Status]] | Current state, roadmap | `projects/` |

## 🔌 Plugin Setup

### Required Community Plugins

1. **Smart Connections** — Semantic search (embeddings)
2. **Templater** — Template engine with user prompts
3. **Dataview** — Query vault as database
4. **Calendar** — Timeline navigation
5. **Tag Wrangler** — Tag management
6. **QuickAdd** — Automation macros

### Installation

1. Open Obsidian → Settings → Community Plugins → Browse
2. Search and install each plugin above
3. Enable them in Community Plugins list
4. Configure via `.obsidian/plugins-config.json`

### Templater Setup

1. Go to Templater settings
2. Set template folder to `.obsidian/templates/`
3. Enable "Trigger Templater on new file creation"
4. Enable "Syntax highlighting on new file"

### Dataview Setup

1. Go to Dataview settings
2. Enable "Enable Dataview JS"
3. Enable "Pretty render inline fields"
4. Disable "Warn on empty result"

## 📊 Vault Analytics

### Files by Type

```dataview
TABLE length(rows) AS Count
FROM ""
WHERE type
GROUP BY type
SORT length(rows) DESC
```

### Patterns by Validation Status

```dataview
TABLE 
  length(filter(rows, (r) => r.validated)) AS Validated,
  length(filter(rows, (r) => !r.validated)) AS Pending,
  round(avg(rows.hit_rate) * 100, 1) + "%" AS "Avg Hit Rate"
FROM "memory/patterns"
FLATTEN [true] AS dummy
GROUP BY dummy AS rows
```

### Recent Activity

```dataview
TABLE type, created, tags
FROM ""
WHERE created
SORT created DESC
LIMIT 15
```

## 🔗 External Links

- **Repository:** `~/antigravity-core-v5-refactor`
- **Design System Engine:** `repos/packages/design-system/`
- **Memfree Components:** `repos/memfree/frontend/components/ui/`
- **Sync Script:** `bash scripts/sync_vault.sh`
- **Health Check:** `python3 templates/obsidian-vault/scripts/obsidian_health.py`

## 🔄 Sync Status

| Source | Destination | Last Sync | Status |
|--------|-------------|-----------|--------|
| `docs/ki/` | `vault/knowledge/ki/` | — | ⏳ Pending |
| `docs/adr/` | `vault/knowledge/adr/` | — | ⏳ Pending |
| `docs/guides/` | `vault/knowledge/guides/` | — | ⏳ Pending |
| `Google Sheet External` | `vault/knowledge/prompt-cases/nano-banana-2/` | — | ⏳ Pending |
| `build-library/` | `vault/memory/patterns/` | — | ⏳ Pending |

Run `bash scripts/sync_vault.sh` to sync.

## 🎯 Next Steps

1. [ ] Install community plugins
2. [ ] Run initial sync: `bash scripts/sync_vault.sh`
3. [ ] Run health check: `python3 templates/obsidian-vault/scripts/obsidian_health.py --check-mcp`
4. [ ] Generate design system: `python3 templates/design/scripts/token_generator.py generate --style glassmorphism`
5. [ ] Create first session retro after C3+ task
6. [ ] Set up Smart Connections indexing
