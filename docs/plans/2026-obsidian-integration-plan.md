# Obsidian Integration Plan — Antigravity Core v5

date: 2026-07-xx
status: draft
tier: T4/C4 (архитектурное решение, cross-domain)
routing: Swarm Path

---

## Диагностика текущего состояния

Что есть сейчас:
- `.agent/memory/memory.jsonl` — flat JSONL, BM25-индексация, нет семантики
- `mcp_profiles.json` — `memory` сервер в каждом профиле, но это generic MCP memory, не Obsidian
- `router.yaml` — `retrieval.engine: bm25`, `top_k: 5`, `min_score: 0.6`
- `.agent/memory/build-library/` — структурированная build-память, но не связана с vault
- Нет semantic search поверх накопленных знаний
- `docs/ki/`, `docs/adr/`, `docs/patterns/` — ценный контент, но агент не может делать semantic retrieval по нему

Ключевые проблемы:
1. BM25 даёт keyword-match, не semantic proximity — агент не находит релевантный контекст по смыслу
2. Память агента (memory.jsonl) и база знаний (docs/) — два несвязанных слоя
3. Нет write-back: агент не записывает выводы обратно в структурированную память
4. MCP профили не различают "поиск по vault" и "поиск по рабочей памяти"

---

## Целевая архитектура

```
Obsidian Vault (~/obsidian-vault или отдельная папка)
├── memory/          ← долгосрочная память агента (obsidian-memory-mcp)
│   ├── decisions/   ← ADR-style записи агента
│   ├── patterns/    ← паттерны из build-library
│   └── sessions/    ← сессионные выводы
├── knowledge/       ← база знаний проекта (из docs/)
│   ├── ki/
│   ├── adr/
│   └── guides/
└── projects/        ← project-specific контекст
    └── antigravity-core/
```

Слои доступа:
- `smart-connections-mcp` → semantic search по всему vault (read-only)
- `obsidian-memory-mcp` → write-back долгосрочной памяти агента
- `Piotr1215/mcp-obsidian` → disk-based доступ без запущенного Obsidian (для CI/headless)

---

## Фазы интеграции

### Фаза 1 — Vault Setup + Disk Bridge (C2, ~2ч)

Цель: минимальный рабочий мост без изменения существующей системы.

1. Создать структуру vault:
```bash
mkdir -p ~/antigravity-vault/{memory/{decisions,patterns,sessions},knowledge/{ki,adr,guides},projects/antigravity-core}
```

2. Добавить `mcp-obsidian` (disk-based) в `mcp_profiles.json`:
```json
"obsidian-disk": {
  "command": "npx",
  "args": ["-y", "mcp-obsidian"],
  "env": { "VAULT_PATH": "~/antigravity-vault" }
}
```

3. Синхронизировать `docs/ki/`, `docs/adr/` → vault/knowledge/ (symlink или rsync-скрипт).

Результат: агент может читать vault через MCP без Obsidian.

---

### Фаза 2 — Semantic Layer (C3, ~4ч)

Цель: заменить BM25-only retrieval на hybrid BM25 + embeddings.

1. Установить Smart Connections плагин в Obsidian vault.

2. Добавить `smart-connections-mcp` в профили:
```json
"obsidian-semantic": {
  "command": "node",
  "args": ["/path/to/smart-connections-mcp/dist/index.js"],
  "env": { "VAULT_PATH": "~/antigravity-vault" }
}
```

3. Обновить `router.yaml`:
```yaml
retrieval:
  engine: "hybrid"          # было: bm25
  semantic_backend: "smart-connections-mcp"
  bm25_weight: 0.4
  semantic_weight: 0.6
  top_k: 8                  # было: 5
  min_score: 0.5            # было: 0.6
```

4. Добавить новый MCP профиль `knowledge` в `mcp_profiles.json`:
```json
"knowledge": {
  "description": "Semantic knowledge retrieval from Obsidian vault",
  "servers": ["filesystem", "memory", "obsidian-semantic", "obsidian-disk"]
}
```

5. Добавить routing rule: T5 (RESEARCH) → профиль `knowledge` вместо `research`.

Результат: агент делает semantic search по накопленным знаниям.

---

### Фаза 3 — Agent Memory Write-Back (C3, ~3ч)

Цель: агент записывает выводы в vault как human-readable Markdown с `[[links]]`.

1. Установить `obsidian-memory-mcp`:
```json
"obsidian-memory": {
  "command": "npx",
  "args": ["-y", "obsidian-memory-mcp"],
  "env": {
    "VAULT_PATH": "~/antigravity-vault",
    "MEMORY_DIR": "memory"
  }
}
```

2. Создать `memory_write_policy.yaml` в `configs/tooling/`:
```yaml
version: "1.0"
write_triggers:
  - event: "task_completed"
    condition: "complexity >= C3"
    target: "memory/sessions/"
    format: "markdown_with_frontmatter"
  - event: "pattern_detected"
    condition: "confidence >= 0.8"
    target: "memory/patterns/"
  - event: "decision_made"
    condition: "task_type in [T4, T5]"
    target: "memory/decisions/"
naming_convention: "YYYY-MM-DD-{task_type}-{slug}.md"
frontmatter_fields:
  - task_id
  - complexity
  - model_used
  - tags
  - related_notes  # [[wikilinks]]
```

3. Добавить `obsidian-memory` в профили `architect` и `swarm`.

4. Добавить skill `obsidian-memory-capture` в `.agent/skills/`:
```markdown
# Memory Capture Skill
После завершения задачи C3+ записывай ключевые выводы в vault:
- Используй obsidian-memory MCP tool
- Добавляй [[wikilinks]] к связанным заметкам
- Frontmatter: task_id, tags, complexity
- Не дублируй существующие записи — проверяй через semantic search
```

Результат: агент накапливает human-readable память в Obsidian graph.

---

### Фаза 4 — Skills + Routing Optimization (C2, ~2ч)

Цель: агент умеет правильно работать с vault-структурой.

1. Добавить `obsidian-skills` (kepano) в `.agent/skills/obsidian/`:
   - Правила работы с Markdown, Canvas, wikilinks
   - Различие: raw notes vs durable memory vs project state vs ADR

2. Обновить `mcp_profiles.json` — добавить `obsidian-disk` и `obsidian-semantic` в профили:
   - `research` → добавить `obsidian-semantic`
   - `architect` → добавить `obsidian-memory`, `obsidian-semantic`
   - `swarm` → добавить все три obsidian-серверов

3. Добавить routing rule в `router.yaml`:
```yaml
obsidian_retrieval:
  enabled: true
  trigger_task_types: ["T4", "T5"]
  min_complexity: "C3"
  pre_task_semantic_search: true
  post_task_memory_write: true
```

---

## Оптимизации существующей системы

### 1. memory.jsonl → Hybrid Store

Текущая проблема: `memory.jsonl` растёт линейно, BM25 деградирует при большом объёме.

Решение:
- Оставить `memory.jsonl` для hot working memory (последние 50 записей, TTL 24h — уже в router.yaml)
- Vault `memory/` — cold durable memory (без TTL, с graph traversal)
- Добавить sync-скрипт: при pruning → архивировать в vault вместо удаления

```yaml
# router.yaml дополнение
memory:
  cold_storage:
    enabled: true
    backend: "obsidian-vault"
    path: "~/antigravity-vault/memory/archive/"
    on_prune: "sync_to_vault"  # было: archive_before_delete
```

### 2. Build Library → Vault Patterns

`.agent/memory/build-library/` содержит validated playbooks. Сейчас они изолированы.

Решение: при `status: validated` → автоматически экспортировать в `vault/memory/patterns/` с wikilinks к связанным ADR.

### 3. docs/ki/ → Vault Knowledge

Текущие KI-файлы — ценный контент, но агент не делает semantic retrieval по ним.

Решение: symlink или rsync `docs/ki/` → `vault/knowledge/ki/` + индексация через Smart Connections.

### 4. MCP Profile Cleanup

Текущая проблема: все профили включают generic `memory` сервер, но нет разделения на:
- working memory (fast, JSONL)
- semantic knowledge (vault, embeddings)
- durable agent memory (vault, write-back)

Решение: добавить 3 специализированных obsidian-сервера и обновить routing rules.

---

## Конфигурационные файлы к созданию/изменению

| Файл | Действие | Фаза |
|------|----------|------|
| `configs/tooling/mcp_profiles.json` | добавить 3 obsidian-профиля | 1,2,3 |
| `configs/orchestrator/router.yaml` | hybrid retrieval, obsidian routing | 2,4 |
| `configs/tooling/memory_write_policy.yaml` | новый файл | 3 |
| `.agent/skills/obsidian/SKILL.md` | новый skill | 4 |
| `scripts/sync_vault.sh` | sync docs/ → vault/ | 1 |
| `.env.example` | добавить VAULT_PATH | 1 |

---

## Ограничения и риски

- `smart-connections-mcp` требует запущенного Smart Connections плагина → для headless/CI использовать `mcp-obsidian` (disk-based)
- Semantic search без чёткой memory taxonomy → шум. Решение: строгая структура папок vault + frontmatter tags
- Write-back без дедупликации → дублирование. Решение: pre-write semantic check через `obsidian-semantic`
- Vault path hardcoded → использовать `$VAULT_PATH` env var везде

---

## Метрики успеха

- Retrieval relevance: top-5 результатов содержат релевантный контекст в >80% случаев (vs ~60% с BM25)
- Memory coverage: C3+ задачи имеют write-back запись в vault
- Graph density: через 30 дней >50% memory-заметок имеют хотя бы 1 `[[wikilink]]`
- Zero regression: существующие BM25-тесты проходят (hybrid mode совместим)
