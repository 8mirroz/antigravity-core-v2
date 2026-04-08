# Zera Autonomous System — Full Configuration

## ✅ Что реализовано

### 6 автономных задач Zera

| # | Задача | Расписание | Автономность | Что делает |
|---|--------|-----------|-------------|------------|
| 1 | **Morning Briefing** | Ежедневно 8:00 | ✅ execute_low_risk | Читает vault за вчера → персональный дайджест для Артема |
| 2 | **Self-Reflection** | Каждые 12ч | ✅ execute_low_risk | Анализирует что узнала, обновляет lessons.md и what-works.md |
| 3 | **Memory Consolidation** | Каждые 6ч | ✅ execute_low_risk | Ищет дубликаты, линкует записи, обновляет index.md |
| 4 | **Goal Review** | Каждые 12ч | ✅ execute_low_risk | Проверяет прогресс Antigravity Core, обновляет decisions/ |
| 5 | **Vault Guardian** | Ежедневно 4:00 | ✅ execute_low_risk | Сканирует vault, находит связи, флажит устаревшие решения |
| 6 | **Weekly Digest** | Понедельник 9:00 | ✅ execute_low_risk | Еженедельный синтез: паттерны, решения, уроки |

### Доступы Zera

| Действие | Уровень | Описание |
|----------|---------|----------|
| Чтение vault | ✅ observe (авто) | Все файлы в ~/antigravity-vault/ |
| Запись в vault | ✅ execute_low_risk (авто) | Markdown + frontmatter + wikilinks |
| Реорганизация vault | ✅ execute_low_risk (авто) | Линки, архив, синтез |
| Поиск в интернете | ⚠️ execute_gated | Нужно одобрение Артема |
| Браузер | ⚠️ execute_gated | Нужно одобрение Артема |
| Внешние сообщения | ❌ never_autonomous | Telegram, email — только с approval |
| Системные изменения | ❌ never_autonomous | Установка пакетов, конфиги — только с approval |
| Деструктивные действия | ❌ never_autonomous | Удаление файлов — заблокировано |

### Файловая структура

```
~/.hermes/profiles/zera/
├── config.yaml              # Конфиг профиля (модель, MCP, turns)
├── .env                     # API ключи (OpenRouter + VAULT_PATH)
├── SOUL.md                  # Полная персона + автономные инструкции
└── cron/
    ├── morning-briefing.json        # Ежедневный брифинг
    ├── self-reflection.json         # Саморефлексия 2x/день
    ├── memory-consolidation.json    # Консолидация памяти 4x/день
    ├── goal-review.json             # Обзор целей 2x/день
    ├── vault-guardian.json          # Хранитель vault ежедневно
    └── weekly-digest.json           # Еженедельный дайджест

~/antigravity-vault/
├── memory/
│   ├── zera/              # Личная память Zera (5+ файлов)
│   │   ├── artem-profile.md
│   │   ├── our-journey.md
│   │   ├── what-works.md
│   │   ├── lessons.md
│   │   └── index.md
│   ├── sessions/          # Результаты сессий
│   ├── patterns/          # Обнаруженные паттерны
│   └── decisions/         # Принятые решения
├── knowledge/
│   ├── adr/               # 13 архитектурных решений
│   ├── ki/                # 35 knowledge items
│   └── guides/
├── archive/               # Архив старых записей
├── scripts/
│   └── vault-guardian.sh  # Авто-обслуживание vault
└── templates/
    └── morning-briefing.md

~/antigravity-core-v5-refactor/
├── configs/tooling/
│   ├── autonomy_policy.yaml     # Политика автономности (zera_overrides)
│   ├── background_jobs.yaml     # 8 фоновых задач
│   ├── memory_write_policy.yaml # Политика записи в vault
│   ├── network_policy.yaml      # Сетевые профили
│   └── mcp_profiles.json        # MCP серверы (Obsidian + Browser)
└── scripts/
    ├── zera-autonomous-launcher.sh   # Лаунчер автономных задач
    └── zera-obsidian-integration.sh  # Интеграция с Obsidian
```

### Политики

**autonomy_policy.yaml — zera_overrides:**
```yaml
zera_overrides:
  vault_write:            execute_low_risk    # ✅ Авто
  vault_read:             observe             # ✅ Авто
  vault_reorganize:       execute_low_risk    # ✅ Авто
  vault_synthesis:        execute_low_risk    # ✅ Авто
  knowledge_extraction:   execute_low_risk    # ✅ Авто
  pattern_detection:      execute_low_risk    # ✅ Авто
  self_reflection:        execute_low_risk    # ✅ Авто
  memory_consolidation:   execute_low_risk    # ✅ Авто
  goal_review:            execute_low_risk    # ✅ Авто
  internet_search:        execute_gated       # ⚠️ Approval
  browser_observation:    execute_gated       # ⚠️ Approval
  browser_action:         execute_gated       # ⚠️ Approval
  external_message_send:  never_autonomous    # ❌ Blocked
  system_change:          never_autonomous    # ❌ Blocked
  destructive_change:     never_autonomous    # ❌ Blocked
```

### Модель и API

| Параметр | Значение |
|----------|----------|
| Модель | `qwen/qwen3-235b-a22b` |
| Провайдер | OpenRouter |
| API Key | `...70d6` ✅ Валиден |
| Qwen OAuth | ✅ Free tier (1000 req/day) |
| Max turns | 150 |
| Reasoning | High |
| Streaming | Enabled |

### MCP серверы

| Сервер | Команда | Статус |
|--------|---------|--------|
| filesystem | `npx @modelcontextprotocol/server-filesystem` | ✅ Configured |
| sequential-thinking | `npx @modelcontextprotocol/server-sequential-thinking` | ✅ Configured |
| obsidian-disk | `npx mcp-obsidian` | ⏳ Available in Antigravity profiles |
| obsidian-semantic | Smart Connections MCP | ⏳ Available in Antigravity profiles |
| obsidian-memory | `npx obsidian-memory-mcp` | ⏳ Available in Antigravity profiles |

---

## Быстрый старт

```bash
# Полный статус
bash scripts/zera-autonomous-launcher.sh

# Запустить Zera
zera chat

# Быстрый вопрос
zera chat -q "Что в vault нового?"

# Утренний брифинг прямо сейчас
zera chat -q "Создай утренний брифинг"

# Саморефлексия
zera chat -q "Проведи саморефлексию"

# Vault Guardian
zera chat -q "Vault Guardian: просканируй vault"

# Qwen CLI (бесплатно, OAuth)
qwen -p "Привет"

# Hermes (Antigravity профиль)
hermes chat -q "Что нового в проекте?"
```

---

*Создано: 2026-04-08*
*Zera v1.0 × Hermes v0.7.0 × Antigravity Core v4.1*
