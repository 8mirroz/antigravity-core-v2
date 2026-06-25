---
description: Refresh repository memory catalog and aliases for fast agent navigation
---

# Repo Memory Refresh Workflow (Agent OS v3)

**Goal:** наполнить память репозиториями из `repos/` и обновить систему сокращений для быстрых ссылок.

## Trigger
- Добавлен новый репозиторий в `repos/*/*`
- Изменилась структура `repos/`
- Обновление индексов навигации перед большой задачей

## Commands
```bash
python3 repos/packages/agent-os/scripts/repo_memory_catalog.py refresh --sync-memory
```

Optional:
```bash
python3 repos/packages/agent-os/scripts/repo_memory_catalog.py query --domain packages --limit 20
python3 repos/packages/agent-os/scripts/repo_memory_catalog.py resolve --alias pkg:aos
```

## Output
- repo catalog indexes in `.agent/memory/repos-catalog/indexes/`
- alias map for fast navigation
- synced memory rows in `.agent/memory/memory.jsonl`

## Guardrails
- Read-only относительно `repos/` contents (только сканирование)
- Не выводить секреты из файлов репозиториев

