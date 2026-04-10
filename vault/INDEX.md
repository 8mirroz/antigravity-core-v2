# 🗂️ Vault Index

> Last updated: 2026-04-11
> Vault: `antigravity-core/vault/` (unified from 3 sources)

## Quick Navigation

- [[MOC]] — Map of Content (main navigation)
- [[README]] — Vault overview

## Structure Overview

```
vault/
│
├── AI Projects/          ← Human-facing project tracking
├── 00_Inbox/             ← Capture inbox
├── 01_Projects/          ← Project context
├── 02_Knowledge/         ← Knowledge base
├── 03_Decisions/         ← Decision log
├── 04_Sessions/          ← Session notes
├── 05_People/            ← People
├── 06_Templates/         ← Templates
├── 07_Maps/              ← Structure maps
├── 99_System/            ← System policies
│
├── knowledge/            ← Project knowledge (synced from docs/)
│   ├── adr/              ← Architecture Decision Records (10+ files)
│   ├── antigravity-atlas/ ← System capabilities
│   ├── design-decisions/ ← UI/motion decisions
│   ├── guides/           ← How-to guides
│   └── ki/               ← Knowledge items (70+ files)
│
├── memory/               ← Agent memory
│   ├── decisions/        ← System decisions
│   ├── groups/           ← Group context
│   ├── patterns/         ← Validated patterns
│   ├── sessions/         ← Session summaries
│   └── zera/             ← Personal agent memory
│
├── intelligence/         ← Agent intelligence
├── loops/                ← Self-improvement loops
├── research/             ← Research & evolution
├── projects/             ← Project context
├── archive/              ← Cold storage
├── templates/            ← Obsidian templates
└── scripts/              ← Sync & management
```

## Статус разделов

| Раздел | Файлов | Статус | Последний update |
|--------|--------|--------|-----------------|
| AI Projects/antigravity-core | 17 | ✅ Updated | 2026-04-11 |
| knowledge/adr | 10+ | ✅ Current | 2026-04-11 |
| knowledge/design-decisions | 6+ | ✅ Synced | 2026-04-11 |
| knowledge/ki | 70+ | ✅ Consolidated | 2026-04-11 |
| knowledge/guides | 30+ | ✅ Consolidated | 2026-04-11 |
| memory/ | 20+ | ✅ Active | 2026-04-11 |
| intelligence/ | 10+ | ✅ Active | 2026-04-11 |
| loops/ | 20+ | ⚠️ Experimental | 2026-04-11 |
| research/ | 15+ | ⚠️ Needs curation | 2026-04-11 |
| 00_Inbox/ | — | 📂 Ready | — |
| 01_Projects/ | 3 | ✅ Active | 2026-04-11 |
| 02_Knowledge/ | 1 | ✅ Active | 2026-04-11 |
| 03_Decisions/ | 1 | ✅ Active | 2026-04-11 |
| 04_Sessions/ | 1 | ✅ Active | 2026-04-11 |
| 06_Templates/ | 6 | ✅ Ready | 2026-04-11 |
| 07_Maps/ | 2 | ✅ Active | 2026-04-11 |
| 99_System/ | 7 | ✅ Active | 2026-04-11 |
| archive/ | — | 📂 Empty (ready) | — |

## Key Relationships

### Sync flows
```
antigravity-core/docs/    →  vault/knowledge/
  ki/                      →  knowledge/ki/
  adr/                     →  knowledge/adr/
  guides/                  →  knowledge/guides/

antigravity-core/.agent/  →  vault/memory/
  memory/memory.jsonl      →  BM25 indexed (separate)
```

### Project tracking
```
AI Projects/antigravity-core/  ↔  projects/antigravity-core/
  (human tracking)                (agent context)
```

## How to Use

### Add new knowledge
1. Place in `knowledge/ki/` or appropriate subdirectory
2. Add front-matter with `created`, `type`, `status`
3. Link from [[MOC]] or relevant index

### Find existing info
1. Use Cmd/Ctrl+O for quick file search
2. Open [[MOC]] for section navigation
3. Use Graph View for visual exploration

### Sync from code
```bash
bash scripts/obsidian/sync_vault.sh
```
