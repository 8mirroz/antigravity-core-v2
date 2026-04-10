# 🗂️ Vault Index

> Last updated: 2026-04-11 (unified)
> Vault: `antigravity-core/vault/`
>
> **See also:** [[INDEX]] (unified structure), [[README]] (overview), [[MOC]] (navigation)

## Структура

```
Obsidian Vault/
│
├── MOC.md                              ← Карта всех разделов
├── VAULT_INDEX.md                      ← Этот файл (структура + описание)
│
├── AI Projects/
│   └── antigravity-core/               ← Human-facing проект трекинг
│       ├── 00-overview.md              ← Статус, цель, скоуп
│       ├── 01-planning/                ← Backlog, план, roadmap
│       ├── 02-stages/                  ← Stage docs
│       ├── 03-research/                ← Research notes
│       ├── 04-memory/                  ← Agent handoffs, context
│       ├── 05-reports/                 ← Аудит, ретроспективы
│       └── 06-agents/                  ← Agent configs
│
├── knowledge/
│   ├── adr/                            ← Architecture Decision Records (10 файлов)
│   ├── design-decisions/               ← Auto-synced из Antigravity Core
│   │   ├── INDEX.md                    ← Навигация + wikilinks
│   │   ├── Design Decisions Map.canvas ← Визуальный граф
│   │   ├── components/                 ← Component решения
│   │   ├── patterns/                   ← Extracted patterns
│   │   ├── motion/                     ← Motion решения
│   │   └── failures/                   ← Anti-patterns (future)
│   └── ki/                             ← Knowledge items (31 файл)
│
├── memory/
│   ├── decisions/                      ← Системные решения (эволюция, конфиги)
│   ├── sessions/                       ← Session summaries
│   ├── groups/                         ← Group context (CLAUDE.md per group)
│   └── zera/                           ← Personal agent memory
│
├── intelligence/
│   ├── agents/                         ← Agent profiles
│   ├── patterns/                       ← Discovered patterns
│   ├── projects/                       ← Project intelligence
│   ├── roles/                          ← Role registry
│   ├── skills/                         ← Skill inventory
│   └── swarm/                          ← Swarm patterns
│
├── loops/                              ← Self-improvement loops
│   ├── agentic-ci/                     ← CI loop
│   ├── darwin-goedel/                  ← Evolution loop
│   ├── karpathy/                       ← Training loop
│   ├── meta-learning/                  ← Meta-improvement
│   ├── pantheon/                       ← Multi-agent evaluation
│   ├── ralph/                          ← Ralph loop
│   ├── rsi/                            ← Recursive self-improvement
│   ├── self-driving/                   ← Autonomous metrics
│   ├── self-improving/                 ← Self-improvement
│   └── self_evolution/                 ← Evolution snapshots
│
├── research/
│   ├── branches/                       ← Experiment branches
│   ├── candidates/                     ← Candidate classes
│   ├── governor/                       ← Governor state
│   ├── manifests/                      ← Governance manifests
│   ├── reports/                        ← Evolution reports
│   └── sources/                        ← Research sources
│
├── templates/
│   ├── morning-briefing.md             ← Daily briefing template
│
├── scripts/
│   └── sync-design-decisions.sh        ← Sync из Antigravity Core
│
└── archive/                            ← Архив устаревших заметок
```

## Ключевые связи

### Двусторонний sync
```
Antigravity Core (код)  ──sync──▶  Obsidian Vault (заметки)
  design-decisions/              →  knowledge/design-decisions/
  .agent/memory/memory.jsonl     →  indexed in BM25
```

### Однонаправленные связи
```
AI Projects/antigravity-core/  →  intelligence/projects/
  (human project tracking)         (agent intelligence)

memory/decisions/              ↔  knowledge/design-decisions/
  (system evolution)               (UI/motion components)
  [разные домены, не дубликаты]
```

## Как использовать

### Добавить новое дизайн-решение
```bash
# В терминале из antigravity-core:
bash repos/packages/memory-bridge/scripts/sync_all.sh

# Или прямо из vault:
bash scripts/sync-design-decisions.sh
```

### Найти прошлое решение
1. Открой [[MOC]] → навигация по разделам
2. Или Cmd/Ctrl+O → поиск по имени файла
3. Или Graph View → визуальная карта связей

---

## Статус разделов

| Раздел | Файлов | Статус | Последний update |
|--------|--------|--------|-----------------|
| AI Projects/antigravity-core | 17 | ✅ Updated | 2026-04-09 |
| knowledge/adr | 10 | ✅ Current | 2026-03-11 |
| knowledge/design-decisions | 6 | ✅ Synced | 2026-04-09 |
| knowledge/ki | 31 | ⚠️ Needs review | Mixed |
| memory/ | 14 | ✅ Active | 2026-04-09 |
| intelligence/ | 10 | ✅ Active | 2026-04-09 |
| loops/ | 20+ | ⚠️ Experimental | 2026-04-09 |
| research/ | 15 | ⚠️ Needs curation | 2026-04-09 |
| scripts/ | 1 | ✅ Created | 2026-04-09 |
| archive/ | 0 | 📂 Empty (ready) | — |
