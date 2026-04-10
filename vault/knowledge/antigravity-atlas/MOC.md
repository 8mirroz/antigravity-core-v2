# 🗺️ Antigravity Atlas — Map of Content

> **Source**: `antigravity-core/docs/ki/ANTIGRAVITY_ATLAS.md`
> **Synced**: 2026-04-10
> **Purpose**: Единая карта всех возможностей системы Antigravity Core

## Разделы

| Раздел | Файл | Описание |
|--------|------|----------|
| 🧠 Capabilities | [[01-capabilities]] | Матрица возможностей системы |
| 🧪 Skills | [[02-skills]] | 47 скиллов (дедуплицированные, со статусами) |
| ⚙️ Workflows | [[03-workflows]] | 44 воркфлоу с описаниями |
| 📜 Experience | [[07-experience]] | Recent experience (живой опыт) |
| 🗺️ Harness Docs | [[04-harness-docs]] | 42 KI документов (аудиты, ретро, бенчмарки) |
| ⚖️ Rules | [[05-rules]] | 12 правил и governance |
| 🛠️ Configs | [[06-configs]] | 88 конфигов (global + tooling + vertical_pack) |

## Как использовать

1. **Найти скилл** → [[02-skills]] → имя → статус → путь к файлу
2. **Найти воркфлоу** → [[03-workflows]] → имя → описание
3. **Проверить конфиг** → [[06-configs]] → слой → файл
4. **Почитать опыт** → [[07-experience]] → recent decisions

## Связи

```
ANTIGRAVITY_ATLAS (repo)
       ↓ sync
knowledge/antigravity-atlas/ (Obsidian)
       ↓ wikilinks
intelligence/ ← knowledge/ ← memory/
```

## Обновление

```bash
# В antigravity-core:
python3 scripts/sync-atlas-to-obsidian.py

# Валидация:
python3 scripts/validate-atlas.py
```
