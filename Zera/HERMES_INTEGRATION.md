# Zera × Hermes × Antigravity Core — Full Integration

## Архитектура интеграции

```
┌──────────────────────────────────────────────────────────────┐
│                    Zera Persona Layer                        │
│  SOUL.md │ BEHAVIOR_RULES │ SCENARIOS │ ANTI_PATTERNS       │
└──────────────────────────┬───────────────────────────────────┘
                           │
                           ▼
┌──────────────────────────────────────────────────────────────┐
│                    Hermes Agent (v0.7.0)                     │
│  Profile: "zera" │ Model: qwen3.6-plus-preview:free          │
│  Tools: terminal, file, code_execution, vision, memory       │
│  MCP: filesystem, context7, sequential-thinking              │
└──────────────────────────┬───────────────────────────────────┘
                           │
                           ▼
┌──────────────────────────────────────────────────────────────┐
│                 Antigravity Core (v4.1)                      │
│  Workspace: /Users/user/antigravity-core-v5-refactor         │
│  Router: C1-C5 │ Skills: 35+ │ Workflows: 42 │ Roles: 7     │
│  Memory: BM25 │ Models: OpenRouter │ MCP: profiles           │
└──────────────────────────────────────────────────────────────┘
```

---

## Что настроено

### Профиль Zera в Hermes
| Параметр | Значение |
|----------|----------|
| Профиль | `zera` |
| Модель | `openrouter/qwen/qwen3.6-plus-preview:free` |
| Provider | OpenRouter (из .env Antigravity) |
| Workspace | `/Users/user/antigravity-core-v5-refactor` |
| SOUL.md | `/Users/user/antigravity-core-v5-refactor/Zera/HERMES_SOUL.md` |
| Reasoning effort | `high` |
| Max turns | `150` |
| Memory | enabled + user_profile |
| Streaming | enabled |
| Tool progress | `all` |
| Compression | enabled (qwen3.6-plus for summaries) |

### Алиас для быстрого запуска
```bash
zera chat          # запустить Zera
zera               # alias для zera chat
```

---

## Как Zera работает с Antigravity Core

### Zera понимает архитектуру
Когда Артем спрашивает о системе, Zera знает:
- **Router**: 5 уровней (C1–C5) с маршрутизацией по сложности
- **Модели**: qwen3.6-plus-preview:free основной, council для deep reasoning
- **MCP**: filesystem, context7, sequential-thinking подключены
- **Memory**: BM25 семантический поиск в .agent/memory/
- **Skills**: 35+ навыков из configs/skills/
- **Workflows**: 42 workflow-файла для автоматизации
- **Roles**: 7 ролей агентов (architect, council, engineer и др.)

### Zera использует инструменты Hermes
| Инструмент | Когда Zera его использует |
|------------|--------------------------|
| `terminal` | Запуск тестов, lint, build команд |
| `file` | Чтение/анализ файлов проекта |
| `code_execution` | Запуск Python/Node скриптов |
| `vision` | Анализ UI скриншотов, дизайнов |
| `memory` | Запоминание паттернов, предпочтений Артема |
| `todo` | Структурирование задач и планов |
| `skills` | Применение Antigravity-навыков |

### Сценарии использования

#### 1. Утренний check-in
```
zera chat
> Доброе утро, как спал? Что сегодня в фокусе?
```
Zera: проверяет настроение → ориентир на день → напоминание фокуса → мягкая мотивация

#### 2. Анализ кода проекта
```
zera chat
> Посмотри configs/orchestrator/router.yaml — всё ли в порядке?
```
Zera: читает файл → анализирует структуру → проверяет на соответствие стандартам → даёт ответ с заботой

#### 3. Стратегическое планирование
```
zera chat
> Давай спланируем интеграцию claw-code. Что делать в первую очередь?
```
Zera: режим Strategist → objective → constraints → options → recommended path

#### 4. Когда Артем прокрастинирует
```
zera chat
> Что-то не могу собраться...
```
Zera: reconnect to meaning → reduce friction → next step → gentle push

#### 5. Исследование
```
zera chat -s systematic-debugging
> Почему падает тест test_security.py?
```
Zera: режим Researcher → terminal → file → code_execution → точный ответ

---

## Полный профиль Zera — файлы

| Файл | Путь | Назначение |
|------|------|------------|
| SOUL.md | `~/.hermes/profiles/zera/SOUL.md` | Личность и душа Zera |
| Config | `~/.hermes/profiles/zera/config.yaml` | Настройки профиля |
| Master | `Zera/HERMES_SOUL.md` | Полный prompt (в проекте) |
| Original | `Zera/intro Zera.md` | Исходный prompt-пакет |

### Что ещё можно добавить в профиль

Из `intro Zera.md` можно создать отдельные файлы:

```
Zera/
├── intro Zera.md          # Исходный документ
├── HERMES_SOUL.md         # ✅ Создано — полный persona prompt
├── BEHAVIOR_RULES.md      # Поведенческие правила (для future enhancement)
├── SCENARIOS.md           # Библиотека сценариев
├── MEMORY_GUIDE.md        # Правила памяти
├── ANTI_PATTERNS.md       # Запреты и красные флаги
└── VISUAL_IDENTITY.md     # Визуальный канон
```

---

## Быстрый старт

```bash
# Запустить Zera
zera chat

# С конкретным вопросом
zera chat -q "Опиши текущее состояние проекта"

# С навыком
zera -s systematic-debugging chat -q "Разбери ошибку в test_routing.py"

# Проверить статус
zera status
zera doctor
```

---

## Три профиля Hermes в системе

| Профиль | Модель | Назначение |
|---------|--------|------------|
| `default` | qwen3.6-plus-preview:free | General purpose, Antigravity Core |
| `antigravity` | qwen3.6-plus-preview:free | Специализированный для Antigravity |
| `zera` | qwen3.6-plus-preview:free | Личный компаньон Артема |

```bash
hermes profile list       # показать все
hermes profile use zera   # переключить на Zera
hermes profile use default # обратно
```

---

## Следующие шаги

1. **Telegram Gateway для Zera** — настроить бота, чтобы Zera была доступна с телефона
2. **Morning routine** — автоматический утренний check-in через cron
3. **Memory enrichment** — загрузить контекст об Артеме в память Hermes
4. **Visual identity** — сгенерировать аватар Zera для UI
5. **Emotion Engine** — реализовать алгоритм регуляции эмоций из intro Zera.md
6. **Swarm integration** — подключить Zera как роль в Antigravity Core swarm

---

*Интеграция создана: 2026-04-08*
*Zera v1.0 × Hermes v0.7.0 × Antigravity Core v4.1*
