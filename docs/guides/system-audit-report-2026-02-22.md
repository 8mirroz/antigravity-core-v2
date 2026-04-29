# Комплексный аудит системной архитектуры Antigravity Core — 2026-02-22

> **Дата:** 2026-02-22  
> **Область:** Workspace `/Users/user/antigravity-core` — полный стек governance, маршрутизации, скиллов, наблюдаемости и безопасности  
> **Статус:** Финальный отчёт  

---

## 0) Резюме (Executive Summary)

Проведён комплексный аудит архитектуры и операционной эффективности рабочего пространства Antigravity Core. Выявлено **16 системных неэффективностей**, **7 прямых противоречий** между конфигурационными и политическими файлами, а также **6 рисков безопасности**.

Наиболее критичная проблема — **коллапс маршрутизации моделей**: три независимых конфигурационных файла (`model_routing.json`, `model_providers.json`, `model_router.yaml`) содержат расходящиеся списки моделей и тиров. При этом тиры `quality` и `reasoning` в `model_router.yaml` маршрутизируют исключительно на бесплатные модели, что полностью нивелирует разницу между уровнями обслуживания. Второй критичный вектор — **отсутствие enforced-гигиены workspace**: директории `logs/`, `test_venv/`, `.pytest_cache/` и пустой файл `QWEN.md` нарушают утверждённый стандарт, но автоматическая валидация отсутствует. Третий P0-приоритет — **безопасность**: `.env` файл (447 байт) значительно превышает `.env.example` (190 байт), при отсутствии `.gitignore` в корне workspace, что создаёт прямой риск утечки секретов.

Система наблюдаемости (observability) фактически **неоперациональна**: два конкурирующих trace-schema существуют параллельно, а `trace_collector.py` генерирует только захардкоженные тестовые данные. Ralph Loop (цикл самоулучшения) сконфигурирован, но ни разу не прошёл более одной итерации.

Governance-документы накопили значительный дрифт: Definition of Done определён в трёх местах с разными критериями, MCP-политика расходится с конфигурацией, `RULES.md` не включает два стандарта добавленных позднее.

**Топ-3 немедленных действия:**
1. Консолидировать три конфига маршрутизации моделей в единый канонический источник с рабочей тировой дифференциацией (issues #1, #8, #7)
2. Организовать ротацию секретов, создать `.gitignore`, санировать пути в коде (security risks #1–#3)
3. Очистить workspace от неавторизованных артефактов и внедрить валидационный скрипт (issue #5)

---

## 1) Методология и скоуп

### Область аудита

Аудит охватил **полный стек** рабочего пространства Antigravity Core:

| Подсистема | Анализируемые артефакты |
|---|---|
| Governance | `RULES.md`, 8+ правил в `configs/rules/`, `DEFINITION_OF_DONE.md`, `META_PROMPT.md` |
| Маршрутизация моделей | `model_routing.json`, `model_providers.json`, `model_router.yaml`, `TASK_ROUTING.md` |
| MCP-профили | `mcp_profiles.json`, `MCP_PROFILE_POLICY_RU.md` (в governance-документах) |
| Скиллы | `ACTIVE_SKILLS.md`, 18 опубликованных скиллов в `configs/skills/`, 11 workflows |
| Наблюдаемость | `trace_schema.json` (v1.0), `agent_os_trace_schema.json` (v2), `trace_collector.py`, `logs/agent_traces.jsonl` |
| Шаблоны | `templates/` (design, nextjs), `sandbox/` |
| Безопасность | `.env`, `.env.example`, MCP-конфиги, `SECURITY_RULES.md`, `optional_adapters.json` |
| Workspace-структура | Корневой уровень, `WORKSPACE_STANDARD.md` |

### Методология

1. **Инвентаризация артефактов** — полный обход файловой структуры workspace
2. **Перекрёстная верификация** — каждый policy-документ проверен на соответствие конфигурационным файлам
3. **Классификация по таксономии** — пять категорий: Bottlenecks, Functional Duplication, Redundant Feedback Loops, Non-Value Waste, Governance Drift
4. **Приоритизация** — трёхуровневая шкала P0 (экстренно) / P1 (стабилизация) / P2 (развитие)
5. **Оценка безопасности** — анализ секретов, путей, allowlists, enforcement-механизмов

### Предшествующий аудит

Предыдущий аудит от 2026-02-15 (`docs/guides/SYSTEM_AUDIT_REPORT_2026-02-15.md`) зафиксировал 9 отсутствующих скиллов. На текущую дату эти данные устарели — скиллы добавлены, но отчёт не обновлён и не ретирован (issue #10).

---

## 2) Карта архитектуры AS-IS

```
┌─────────────────────────────────────────────────────────────────────┐
│                        USER REQUEST                                 │
└──────────────────────────────┬──────────────────────────────────────┘
                               │
                               ▼
┌─────────────────────────────────────────────────────────────────────┐
│                    GOVERNANCE LAYER                                  │
│  ┌──────────┐ ┌──────────────┐ ┌─────────────┐ ┌───────────────┐  │
│  │ RULES.md │ │ GLOBAL_RULE  │ │ META_PROMPT │ │ SECURITY_RULES│  │
│  └──────────┘ └──────────────┘ └─────────────┘ └───────────────┘  │
│  ┌──────────────┐ ┌───────────────┐ ┌──────────────────────────┐  │
│  │ AGENT_ONLY   │ │ BUILD_PROFILE │ │ ENGINEERING_STANDARDS [!] │  │
│  └──────────────┘ └───────────────┘ └──────────────────────────┘  │
│  ┌─────────────────────┐ ┌──────────────────────────────────────┐  │
│  │ LEGACY_CODE_PROT [!]│ │ WORKSPACE_STANDARD                   │  │
│  └─────────────────────┘ └──────────────────────────────────────┘  │
│  [!] = Не включены в RULES.md reading order (issue #16)           │
└──────────────────────────────┬──────────────────────────────────────┘
                               │
                               ▼
┌─────────────────────────────────────────────────────────────────────┐
│                 TRIAGE & ROUTING LAYER                               │
│                                                                     │
│  ┌──────────────────┐  ┌──────────────────┐  ┌──────────────────┐  │
│  │ model_routing    │  │ model_providers  │  │ model_router     │  │
│  │ .json            │  │ .json            │  │ .yaml            │  │
│  │ (C1-C5 mapping)  │  │ (провайдеры/     │  │ (тиры: free/     │  │
│  │                  │  │  модели)         │  │  light/quality/  │  │
│  │ C1/C2→free [!]   │  │                  │  │  reasoning)      │  │
│  └──────────────────┘  └──────────────────┘  └──────────────────┘  │
│  [!] 3 конфига расходятся (issue #1); все тиры → free (issue #8)   │
│                                                                     │
│  ┌──────────────────┐  ┌──────────────────┐                        │
│  │ TASK_ROUTING.md  │  │ mcp_profiles     │                        │
│  │ (stale model     │  │ .json            │                        │
│  │  names, #7)      │  │ (drift vs        │                        │
│  └──────────────────┘  │  policy, #4)     │                        │
│                        └──────────────────┘                        │
│                                                                     │
│  ┌──────────────────────────────────────────────────────────────┐  │
│  │ Workflows: v2 & v3-free-first (overlap, #14)                 │  │
│  └──────────────────────────────────────────────────────────────┘  │
└──────────────────────────────┬──────────────────────────────────────┘
                               │
                               ▼
┌─────────────────────────────────────────────────────────────────────┐
│                 SKILLS & EXECUTION LAYER                            │
│                                                                     │
│  ┌───────────────────────────────────────────────────────────────┐ │
│  │ 18 published skills (configs/skills/)                         │ │
│  │ ├── design-system-architect, e-commerce, telegram-*           │ │
│  │ ├── ui-premium, visual-intelligence                           │ │
│  │ └── superpowers/ (11 sub-skills)                              │ │
│  │     ├── writing-skills [!], using-superpowers [!]             │ │
│  │     │   [!] Не в ACTIVE_SKILLS.md (#11)                       │ │
│  │     └── brainstorming, debugging, TDD, plans...               │ │
│  └───────────────────────────────────────────────────────────────┘ │
│                                                                     │
│  ┌───────────────────────────────────────────────────────────────┐ │
│  │ ACTIVE_SKILLS.md — реестр (неполный, #11)                     │ │
│  └───────────────────────────────────────────────────────────────┘ │
└──────────────────────────────┬──────────────────────────────────────┘
                               │
                               ▼
┌─────────────────────────────────────────────────────────────────────┐
│                 OBSERVABILITY LAYER                                  │
│                                                                     │
│  ┌──────────────────┐  ┌──────────────────┐                        │
│  │ trace_schema     │  │ agent_os_trace   │                        │
│  │ .json v1.0       │  │ _schema.json v2  │                        │
│  │ (flat)           │  │ (event-based)    │                        │
│  └────────┬─────────┘  └──────────────────┘ ← не используется     │
│           │                                                         │
│           ▼                                                         │
│  ┌──────────────────┐  ┌──────────────────┐                        │
│  │ trace_collector  │→ │ agent_traces     │                        │
│  │ .py              │  │ .jsonl           │                        │
│  │ (hardcoded test  │  │ (3 identical     │                        │
│  │  data only, #9)  │  │  test entries)   │                        │
│  └──────────────────┘  └──────────────────┘                        │
│                                                                     │
│  ┌──────────────────────────────────────────┐                      │
│  │ Ralph Loop: max 7 iter, actual = 1 (#13) │                      │
│  └──────────────────────────────────────────┘                      │
└─────────────────────────────────────────────────────────────────────┘
                               │
                               ▼
┌─────────────────────────────────────────────────────────────────────┐
│                      WORK ZONES                                     │
│                                                                     │
│  sandbox/ ──promotion──► repos/                                    │
│  ├── canonical-node-tool                                           │
│  ├── canonical-scraper                                             │
│  ├── interior-design-ui                                            │
│  ├── template-nextjs                                               │
│  ├── template-scraping                                             │
│  └── template-telegram                                             │
│                                                                     │
│  templates/ (mostly empty, #15)                                    │
│  ├── design/ ← единственный с контентом                            │
│  └── nextjs/ ← 2 UI файла, нет runnable app                       │
│                                                                     │
│  docs/ki, docs/patterns, docs/guides, docs/adr                    │
│                                                                     │
│  [UNAUTHORIZED] logs/, test_venv/, .pytest_cache/,                 │
│                 QWEN.md, AGENT_TERMINAL_RULES.md (#5)              │
└─────────────────────────────────────────────────────────────────────┘
```

---

## 3) Реестр неэффективностей (16 пунктов)

| # | Симптом | Первопричина | Категория | Приоритет | Файлы-evidence |
|---|---------|-------------|-----------|-----------|----------------|
| 1 | Три отдельных конфига маршрутизации моделей с расходящимися списками | Нет единого источника правды; развивались независимо | Functional Duplication | **P0** | `configs/tooling/model_routing.json`, `configs/tooling/model_providers.json`, `.agent/config/model_router.yaml` |
| 2 | Notes в `model_routing.json` утверждают «C1/C2→light», но фактический маппинг C1/C2→free | Copy-paste drift в поле notes | Governance Drift | P2 | `configs/tooling/model_routing.json` |
| 3 | Два trace-schema: v1.0 (flat) и v2 (event-based); `trace_collector.py` использует только v1 | Две схемы созданы в разное время без согласования | Functional Duplication | **P1** | `configs/tooling/trace_schema.json`, `configs/tooling/agent_os_trace_schema.json`, `configs/tooling/trace_collector.py` |
| 4 | MCP_PROFILE_POLICY core profile = «git, fetch», но `mcp_profiles.json` core = «filesystem, github, memory, context7» — нет git, нет fetch | Policy-документ и конфигурация разошлись | Governance Drift | **P1** | `configs/tooling/mcp_profiles.json`, governance-документация MCP |
| 5 | Неавторизованные директории/файлы в корне: `logs/`, `test_venv/`, `.pytest_cache/`, `QWEN.md` (0 байт), `AGENT_TERMINAL_RULES.md` | Нет автоматического enforcement WORKSPACE_STANDARD | Non-Value Waste | **P0** | Root-level файлы, `configs/rules/WORKSPACE_STANDARD.md` |
| 6 | DoD (Definition of Done) определён в 3 местах с разными критериями | Органический рост без консолидации | Functional Duplication | **P1** | `configs/rules/WORKSPACE_STANDARD.md`, `configs/checklists/DEFINITION_OF_DONE.md`, `configs/rules/META_PROMPT.md` |
| 7 | `TASK_ROUTING.md` ссылается на модели, отсутствующие в `model_providers.json` (Gemini 3.1, Cline M2.5, Haiku 4.5, Opus 4.6) | Markdown-политика написана до обновления provider-конфигурации | Governance Drift | **P1** | `configs/rules/TASK_ROUTING.md`, `configs/tooling/model_providers.json` |
| 8 | `model_router.yaml` тиры quality и reasoning используют ТОЛЬКО free-модели — нет дифференциации от free tier | Стратегия free-first без fallback на платные модели | Bottleneck | **P0** | `.agent/config/model_router.yaml` |
| 9 | Все 3 записи trace-лога — идентичные тестовые данные, реальных traces нет | `trace_collector.py` `__main__` генерирует захардкоженные тестовые данные; наблюдаемость нефункциональна | Redundant Loop | **P1** | `configs/tooling/trace_collector.py`, `logs/agent_traces.jsonl` |
| 10 | Предыдущий аудит (2026-02-15) устарел — его нахождение о 9 missing skills более не актуально | Нет процесса ретирования/обновления результатов аудитов | Non-Value Waste | P2 | `docs/guides/SYSTEM_AUDIT_REPORT_2026-02-15.md` |
| 11 | Два доступных скилла (writing-skills, using-superpowers) есть в `configs/skills/`, но отсутствуют в `ACTIVE_SKILLS.md` | Скиллы не зарегистрированы в активном наборе | Non-Value Waste | P2 | `configs/skills/superpowers/writing-skills/SKILL.md`, `configs/skills/superpowers/using-superpowers/SKILL.md`, `configs/skills/ACTIVE_SKILLS.md` |
| 12 | Директория `configs/skills/` не задокументирована в каноническом дереве `WORKSPACE_STANDARD` | Стандарт не обновлён при добавлении `skills/` | Governance Drift | **P1** | `configs/rules/WORKSPACE_STANDARD.md` |
| 13 | Ralph Loop сконфигурирован в `model_router.yaml` (max 7 итераций), но реальных данных нет — все traces показывают iteration=1 | Цикл самоулучшения — aspirational, не operational | Redundant Loop | **P1** | `.agent/config/model_router.yaml`, `logs/agent_traces.jsonl` |
| 14 | Два конкурирующих multi-agent routing workflows (v2 и v3-free-first) покрывают одну область | v3 заявляет «does not override» v2, но они перекрываются | Functional Duplication | **P1** | Workflow-конфигурации v2, v3-free-first |
| 15 | Шаблоны нефункциональны: только `design/` имеет контент; `nextjs/` — 2 UI файла без runnable app; нет `telegram/` или `scraping/` в `templates/` | Никогда не были заполнены | Bottleneck | P2 | `templates/design/`, `templates/nextjs/` |
| 16 | `ENGINEERING_STANDARDS.md` и `LEGACY_CODE_PROTECTION.md` не включены в reading order `RULES.md` | Добавлены после написания `RULES.md` | Governance Drift | **P1** | `RULES.md`, `configs/rules/ENGINEERING_STANDARDS.md`, `configs/rules/LEGACY_CODE_PROTECTION.md` |

---

## 4) Классификация по категориям

### 4.1 Узкие места (Bottlenecks)

**Issues: #8, #13, #15**

#### Issue #8 — Коллапс тировой дифференциации моделей (P0)

`model_router.yaml` определяет четыре тира: `free`, `light`, `quality`, `reasoning`. Однако тиры `quality` и `reasoning` содержат **исключительно бесплатные модели**, что фактически уничтожает целевое назначение тировой системы. Агент, запрашивающий качественную (quality) или аналитическую (reasoning) обработку, получает ту же инфраструктуру, что и при бесплатном (free) запросе.

**Системный эффект:**
- Задачи C3–C5 (сложные, критичные) не получают адекватных модельных ресурсов
- Противоречие с `model_providers.json`, который определяет paid-модели для reasoning (gpt-5.3, opus)
- Полная невозможность A/B-тестирования качества между тирами

#### Issue #13 — Ralph Loop неоперационален (P1)

Цикл самоулучшения (Ralph Loop) сконфигурирован с лимитом в 7 итераций, но ни одна сессия не продвинулась дальше iteration=1. Это означает, что механизм обратной связи, предназначенный для итеративного улучшения выходов агента, существует только декларативно.

**Системный эффект:**
- Отсутствие self-correction для сложных задач
- Конфигурация потребляет когнитивную нагрузку при onboarding без пользы

#### Issue #15 — Нефункциональные шаблоны (P2)

Директория `templates/` заявлена как источник стартовых шаблонов для проектов, но:
- `templates/design/` — единственная с реальным содержимым (CSS-тема, Tailwind-пресет)
- `templates/nextjs/` — два UI-компонента (`Button.tsx`, `Dialog.tsx`) без каркаса приложения
- Директории `telegram/` и `scraping/` отсутствуют, хотя скиллы для них существуют

**Системный эффект:**
- Каждый новый проект стартует с нуля вместо использования шаблонов
- Скиллы telegram-bot и telegram-miniapp не имеют соответствующей шаблонной инфраструктуры

---

### 4.2 Дублирование функций (Functional Duplication)

**Issues: #1, #3, #6, #14**

#### Issue #1 — Три конфигурации маршрутизации моделей (P0)

| Конфиг | Назначение | Проблема |
|--------|-----------|----------|
| `configs/tooling/model_routing.json` | C1–C5 маппинг на тиры | C1/C2→free (notes говорят light) |
| `configs/tooling/model_providers.json` | Провайдеры и модели по ролям | Содержит paid-модели для reasoning |
| `.agent/config/model_router.yaml` | Тиры и Ralph Loop | Все тиры → free |

**Стратегия дедупликации:**
Создать единый `model_config.yaml` с каноническим маппингом: `complexity → tier → model list (с fallback)`. Остальные два файла сделать генерируемыми или депрекнуть.

#### Issue #3 — Два trace-schema (P1)

| Schema | Версия | Формат | Статус |
|--------|--------|--------|--------|
| `trace_schema.json` | v1.0 | Flat (task_id, model, tokens, latency, success) | Используется `trace_collector.py` |
| `agent_os_trace_schema.json` | v2 | Event-based (session, events[], metrics) | Не используется |

**Стратегия дедупликации:**
Принять v2 как целевую (event-based архитектура более выразительна). Мигрировать `trace_collector.py` на v2. Ретировать v1 после миграции.

#### Issue #6 — Три определения DoD (P1)

| Источник | Скоуп определения |
|----------|--------------------|
| `WORKSPACE_STANDARD.md` | Встроен в стандарт workspace |
| `DEFINITION_OF_DONE.md` | Выделенный чеклист |
| `META_PROMPT.md` | Встроен в мета-промпт |

**Стратегия дедупликации:**
Сделать `DEFINITION_OF_DONE.md` единственным каноническим источником. `WORKSPACE_STANDARD` и `META_PROMPT` должны ссылаться на него через relative link.

#### Issue #14 — Два перекрывающихся workflow (P1)

Workflows v2 и v3-free-first покрывают одну и ту же область multi-agent routing. v3 объявляет, что «не переопределяет» v2, но на практике они конкурируют за маршрутизацию.

**Стратегия дедупликации:**
Объединить в один workflow с конфигурируемым параметром `cost_strategy: free_first | balanced`. Удалить дублирующий workflow.

---

### 4.3 Избыточные циклы обратной связи (Redundant Feedback Loops)

**Issues: #9, #13**

#### Issue #9 — Trace-система генерирует только тестовые данные (P1)

`trace_collector.py` содержит блок `__main__`, который генерирует три идентичные тестовые записи с захардкоженными данными. Файл `logs/agent_traces.jsonl` содержит исключительно эти тестовые записи. Таким образом:

- **Реальных traces нет** — ни одна фактическая операция агента не была зафиксирована
- **Observability loop замкнут на самого себя** — данные генерируются и потребляются одним и тем же компонентом
- Нет возможности проанализировать реальную производительность, latency, success rate

**Разница operational vs aspirational:**
- Компонент написан и структурно корректен (operational scaffolding)
- Интеграция с реальным контуром агента отсутствует (aspirational intent)

#### Issue #13 — Ralph Loop (P1)

Ralph Loop заявлен как механизм итеративного самоулучшения (до 7 итераций). Однако:

- Все trace-записи показывают `iteration=1`
- Нет триггеров для запуска следующей итерации (нет quality gate)
- Нет метрик, по которым определяется, нужна ли следующая итерация

**Оценка:** Конфигурация Ralph Loop является проектным намерением (aspirational), не operational-системой. Для ввода в эксплуатацию необходимо определить quality gate и feedback signal.

---

### 4.4 Ресурсоёмкие процессы без добавленной стоимости (Non-Value Waste)

**Issues: #5, #10, #11**

#### Issue #5 — Неавторизованные артефакты в корне workspace (P0)

| Артефакт | Размер/Статус | Проблема |
|----------|--------------|---------|
| `logs/` | Содержит `agent_traces.jsonl` с тестовыми данными | Не в каноническом дереве; данные нефункциональны |
| `test_venv/` | Полный Python 3.12 venv с pip | Должен быть в `.gitignore`; потребляет пространство |
| `.pytest_cache/` | Кэш pytest | Должен быть в `.gitignore` |
| `QWEN.md` | 0 байт | Пустой файл, назначение неясно |
| `AGENT_TERMINAL_RULES.md` | 741 байт | Не документирован в WORKSPACE_STANDARD |

**Системный эффект:**
- Захламление корневого уровня снижает навигируемость
- `test_venv/` может содержать сотни файлов pip (наблюдаются 100+ файлов в listing)
- Отсутствие `.gitignore` в корне workspace увеличивает риск коммита артефактов

#### Issue #10 — Устаревший аудит-отчёт (P2)

`SYSTEM_AUDIT_REPORT_2026-02-15.md` зафиксировал 9 отсутствующих скиллов. По состоянию на текущую дату скиллы добавлены, но отчёт не помечен как устаревший. Это создаёт риск ложных выводов при чтении.

**Рекомендация:** Добавить в заголовок предыдущего отчёта метку `> ⚠️ SUPERSEDED by SYSTEM_AUDIT_REPORT_2026-02-22.md` и обновить индексные ссылки.

#### Issue #11 — Незарегистрированные скиллы (P2)

Два скилла присутствуют в `configs/skills/superpowers/`:
- `writing-skills/SKILL.md`
- `using-superpowers/SKILL.md`

Но не включены в `ACTIVE_SKILLS.md`. Это означает, что агент может не обнаружить их при инвентаризации скиллов, если реестр является единственным источником discovery.

---

### 4.5 Дрифт политик и governance (Governance Drift)

**Issues: #2, #4, #7, #12, #16**

#### Матрица перекрёстных ссылок

| Issue | Policy-документ | Config-файл | Характер расхождения |
|-------|----------------|-------------|---------------------|
| #2 | Notes в `model_routing.json` | Routing в `model_routing.json` | Внутреннее: notes «C1/C2→light» vs mapping C1/C2→free |
| #4 | `MCP_PROFILE_POLICY_RU.md` (core: git, fetch) | `mcp_profiles.json` (core: filesystem, github, memory, context7) | Набор инструментов не совпадает: git≠github, fetch отсутствует |
| #7 | `TASK_ROUTING.md` (Gemini 3.1, Cline M2.5, Haiku 4.5, Opus 4.6) | `model_providers.json` | Названия моделей в Markdown отсутствуют в provider-списке |
| #12 | `WORKSPACE_STANDARD.md` (configs/ = rules, checklists, tooling) | Фактическая структура: configs/ имеет также skills/ | Стандарт не обновлён при добавлении новой директории |
| #16 | `RULES.md` (reading order) | `ENGINEERING_STANDARDS.md`, `LEGACY_CODE_PROTECTION.md` | Два стандарта не включены в reading order |

#### Паттерн дрифта

Все пять случаев демонстрируют один и тот же антипаттерн: **артефакт X был создан/изменён, но зависимые артефакты Y не были обновлены**. Корневая причина — отсутствие автоматизированной cross-reference validation.

**Рекомендация уровня системы:** Внедрить CI-step или pre-commit hook, который проверяет:
1. Все модели, упомянутые в Markdown-файлах, существуют в `model_providers.json`
2. `RULES.md` reading order содержит все файлы из `configs/rules/`
3. `WORKSPACE_STANDARD` каноническое дерево соответствует фактической структуре
4. `ACTIVE_SKILLS.md` содержит все скиллы из `configs/skills/`

---

## 5) Матрица противоречий

| # | Левый источник | Правый источник | Характер конфликта | Направление разрешения |
|---|---------------|----------------|-------------------|----------------------|
| 1 | `model_routing.json` notes: «C1/C2→light» | `model_routing.json` mapping: C1/C2→free | Внутреннее противоречие: документация vs код | Синхронизировать notes с фактическим маппингом; определить, должен ли C1/C2 быть free или light |
| 2 | `model_router.yaml` reasoning tier = все free-модели | `model_providers.json` reasoning = gpt-5.3, opus (paid) | Конфликт стратегий: free-first vs quality-first | Определить fallback-цепочку: free → paid для reasoning tier |
| 3 | `TASK_ROUTING.md` C3 Coder = «GPT-5.3-Codex» | `model_routing.json` C3 → quality tier (glm-5, kimi, gemini-pro) | Markdown ссылается на несуществующий маппинг | Обновить `TASK_ROUTING.md` в соответствии с единым каноническим конфигом |
| 4 | `MCP_PROFILE_POLICY_RU.md` core = «filesystem, git, memory, fetch, context7» | `mcp_profiles.json` core = «filesystem, github, memory, context7» | git≠github; fetch отсутствует в конфиге | Привести policy в соответствие с конфигом или добавить недостающие инструменты |
| 5 | `WORKSPACE_STANDARD` configs/ = {rules, checklists, tooling} | Фактическая структура: configs/ также содержит skills/ | Стандарт не отражает реальность | Добавить `skills/` в каноническое дерево `WORKSPACE_STANDARD` |
| 6 | `MODEL_ROUTING_POLICY_RU` «C1/C2 всегда light» | `model_routing.json` C1/C2 → free | Policy на русском расходится с конфигурацией | Единый источник правды для маппинга; policy-документы генерируются или ссылаются |
| 7 | `WORKFLOW_STANDARD` «C4/C5 always reasoning; C1/C2 light» | `model_router.yaml` все тиры = free | Workflow-стандарт заявляет разные тиры, конфиг всё сводит к free | Реализовать тировую дифференциацию в `model_router.yaml` согласно workflow-стандарту |

---

## 6) Профиль безопасности

| # | Риск | Приоритет | Описание | Рекомендация |
|---|------|-----------|----------|-------------|
| 1 | Секреты в plaintext в локальных MCP-конфигах | **P0** | Файлы `~/.codex/config.toml`, `~/.gemini/...` содержат API-ключи в открытом виде. Нет свидетельств ротации секретов | Внедрить secret manager (vault/keychain); установить политику ротации; проверить, что конфиги не коммитятся в git |
| 2 | `.env` значительно больше `.env.example`; нет `.gitignore` в корне | **P1** | `.env` = 447 байт vs `.env.example` = 190 байт — в `.env` потенциально содержатся секреты, не описанные в example. Отсутствие `.gitignore` в корне workspace создаёт риск случайного коммита | Создать `.gitignore` в корне; провести аудит содержимого `.env`; выровнять с `.env.example` |
| 3 | Захардкоженный абсолютный путь с username в `trace_collector.py` | **P1** | Код содержит абсолютный путь с именем пользователя, что раскрывает информацию о системе | Заменить на относительный путь или переменную окружения |
| 4 | MCP filesystem allowlist слишком широкий | **P1** | Allowlist предоставляет доступ к 3 директориям без fine-grained ограничений | Сузить allowlist до минимально необходимых путей; добавить deny-patterns |
| 5 | `SECURITY_RULES.md` политики без механизма enforcement | P2 | Правила безопасности описаны декларативно, но нет CI/CD gates или runtime checks | Внедрить automated checks (lint rules, pre-commit hooks) для критичных политик |
| 6 | Optional adapters с env-flag gates, но без политики ротации секретов | P2 | `optional_adapters.json` определяет адаптеры, активируемые через env-переменные, но нет процедуры ротации | Определить rotation schedule; документировать в SECURITY_POLICY |

> ⚠️ **Примечание:** Фактические значения секретов намеренно не раскрываются в данном отчёте.

---

## 7) Тепловая карта критичности

### Визуальная сводка

```
P0 ████████████████████████  КРИТИЧНО — немедленное действие
P1 ████████████████████████████████████████████  СТАБИЛИЗАЦИЯ — 3–7 дней
P2 ████████████████████  РАЗВИТИЕ — 1–3 недели
```

### Детализация

| Приоритет | Issue # | Краткое описание | Обоснование приоритета |
|-----------|---------|-----------------|----------------------|
| **P0** | #1 | 3 конфига маршрутизации моделей | Фундаментальный конфликт — агент получает непредсказуемые модели |
| **P0** | #8 | Все тиры → free модели | Обесценивает всю систему тиров; задачи C3–C5 деградируют |
| **P0** | #5 | Неавторизованные корневые артефакты | Нарушение стандарта + отсутствие .gitignore = риск утечки |
| **P0** | Sec #1 | Plaintext секреты в MCP-конфигах | Прямой риск компрометации API-ключей |
| **P1** | #3 | Два trace-schema | Блокирует развитие observability |
| **P1** | #4 | MCP policy vs config drift | Агент может получить неверный набор инструментов |
| **P1** | #6 | Три DoD | Неоднозначность критериев завершения задач |
| **P1** | #7 | Stale model names в TASK_ROUTING | Маршрутизация по документации → несуществующие модели |
| **P1** | #9 | Trace-система нефункциональна | Нулевая наблюдаемость в продуктиве |
| **P1** | #12 | skills/ не в WORKSPACE_STANDARD | Новые контрибьюторы не видят часть структуры |
| **P1** | #13 | Ralph Loop aspirational | Заявленная capability не работает |
| **P1** | #14 | Два перекрывающихся workflow | Неопределённость маршрутизации multi-agent |
| **P1** | #16 | RULES.md reading order неполный | Два стандарта не читаются агентом |
| **P1** | Sec #2 | .env без .gitignore | Риск утечки секретов при коммите |
| **P1** | Sec #3 | Hardcoded путь в trace_collector | Раскрытие информации о системе |
| **P1** | Sec #4 | Широкий MCP allowlist | Избыточные права доступа |
| **P2** | #2 | Notes drift в model_routing | Косметический, но путающий |
| **P2** | #10 | Стале аудит-отчёт | Ложные выводы при чтении |
| **P2** | #11 | 2 скилла не в ACTIVE_SKILLS | Потеря discoverability |
| **P2** | #15 | Пустые шаблоны | Снижение velocity при старте проектов |
| **P2** | Sec #5 | SECURITY_RULES без enforcement | Декларативная безопасность |
| **P2** | Sec #6 | Нет ротации для adapters | Долгоживущие секреты |

---

## 8) Комплексные рекомендации по оптимизации

### 8.1 Реинжиниринг маршрутизации моделей (P0)

**Адресует:** issues #1, #8, #7, #2, противоречия #1–#3, #6–#7

**Действия:**

1. **Создать единый канонический конфиг** `configs/tooling/model_config.yaml`:
   ```yaml
   complexity_tiers:
     C1: { tier: free, models: [...] }
     C2: { tier: free, models: [...] }
     C3: { tier: quality, models: [paid_model_1, paid_model_2], fallback: [free_model_1] }
     C4: { tier: reasoning, models: [gpt-5.3, opus], fallback: [quality_free_models] }
     C5: { tier: reasoning, models: [gpt-5.3, opus], fallback: [quality_free_models] }
   ```

2. **Реализовать fallback-цепочку** для тиров quality и reasoning: primary → paid models; fallback → free models (issue #8)

3. **Депрекнуть** `model_routing.json` и `model_providers.json` — пометить deprecated header; генерировать из canonical config при необходимости обратной совместимости

4. **Обновить `TASK_ROUTING.md`** (issue #7): заменить устаревшие имена моделей (Gemini 3.1, Cline M2.5, Haiku 4.5, Opus 4.6) на актуальные из нового канонического конфига

5. **Исправить notes drift** (issue #2): удалить или синхронизировать notes-поля с фактическим маппингом

6. **Обновить `MODEL_ROUTING_POLICY_RU`** и `WORKFLOW_STANDARD` для соответствия новому конфигу (противоречия #6, #7)

**Критерий успеха:** Единственный конфиг маршрутизации; `grep -r "model_routing.json\|model_providers.json"` в policy-файлах → 0 ссылок на deprecated конфиги; quality и reasoning тиры содержат paid-модели.

---

### 8.2 Очистка workspace и enforcement (P0)

**Адресует:** issues #5, #12

**Действия:**

1. **Удалить неавторизованные артефакты:**
   - `rm -rf test_venv/ .pytest_cache/ logs/`
   - `rm QWEN.md`
   - Определить статус `AGENT_TERMINAL_RULES.md` — интегрировать в governance layer или удалить

2. **Создать `.gitignore` в корне** workspace:
   ```gitignore
   .env
   test_venv/
   .pytest_cache/
   logs/
   node_modules/
   __pycache__/
   *.pyc
   .DS_Store
   ```

3. **Обновить `WORKSPACE_STANDARD.md`** — добавить `configs/skills/` в каноническое дерево (issue #12):
   ```
   configs/
   ├── rules/
   ├── checklists/
   ├── skills/      ← NEW
   └── tooling/
   ```

4. **Создать валидационный скрипт** `scripts/validate_workspace.sh`:
   - Проверяет, что корневой уровень содержит только разрешённые файлы/директории
   - Проверяет наличие `.gitignore`
   - Может запускаться как pre-commit hook

**Критерий успеха:** `ls` в корне не содержит `test_venv/`, `.pytest_cache/`, `logs/`, `QWEN.md`; `.gitignore` существует; `WORKSPACE_STANDARD` включает `skills/`.

---

### 8.3 Консолидация наблюдаемости (P1)

**Адресует:** issues #3, #9, #13

**Действия:**

1. **Принять `agent_os_trace_schema.json` v2 как целевую схему** (issue #3):
   - Event-based архитектура позволяет фиксировать сложные multi-step операции
   - Мигрировать `trace_collector.py` на v2 формат
   - Ретировать `trace_schema.json` v1.0 (пометить deprecated)

2. **Рефакторинг `trace_collector.py`** (issue #9):
   - Удалить `__main__` блок с захардкоженными тестовыми данными
   - Реализовать интеграцию с реальным контуром агента (hook into agent execution pipeline)
   - Заменить абсолютный путь на `Path(__file__).parent / ...` или переменную окружения (security risk #3)

3. **Операционализация Ralph Loop** (issue #13):
   - Определить quality gate: метрика, по которой принимается решение о следующей итерации (например: test pass rate, lint score, user satisfaction signal)
   - Реализовать feedback signal: результат iteration N → input для iteration N+1
   - Начать с max 3 итераций вместо 7 для безопасного ввода

4. **Очистить `logs/agent_traces.jsonl`** — удалить тестовые данные; начать с пустого файла

**Критерий успеха:** Единая trace-schema v2; `trace_collector.py` генерирует реальные traces при выполнении задач; Ralph Loop проходит ≥2 итерации на реальной задаче.

---

### 8.4 Нормализация governance (P1)

**Адресует:** issues #6, #16, #4, #14

**Действия:**

1. **Единый DoD** (issue #6):
   - `configs/checklists/DEFINITION_OF_DONE.md` — единственный канонический источник
   - `WORKSPACE_STANDARD.md` → ссылка: `см. [DEFINITION_OF_DONE.md](../checklists/DEFINITION_OF_DONE.md)`
   - `META_PROMPT.md` → ссылка на тот же файл; удалить inline-определение

2. **Обновить reading order в `RULES.md`** (issue #16):
   ```markdown
   ## Reading Order
   1. GLOBAL_RULE_RU.md
   2. AGENT_ONLY.md
   3. BUILD_PROFILE.md
   4. META_PROMPT.md
   5. SECURITY_RULES.md
   6. WORKSPACE_STANDARD.md
   7. TASK_ROUTING.md
   8. ENGINEERING_STANDARDS.md      ← ADD
   9. LEGACY_CODE_PROTECTION.md     ← ADD
   ```

3. **Выравнивание MCP policy-config** (issue #4):
   - Определить canonical набор инструментов для core profile
   - Если `github` заменяет `git` — зафиксировать в policy
   - Если `fetch` необходим — добавить в `mcp_profiles.json`
   - Обновить `MCP_PROFILE_POLICY_RU.md`

4. **Объединить workflows v2 и v3** (issue #14):
   - Создать единый workflow с параметром `cost_strategy`
   - Документировать, что v3-free-first поглощён в v2 как конфигурация

**Критерий успеха:** `grep -r "Definition of Done\|DoD"` → единственная каноническая ссылка; `RULES.md` содержит все 9 rule-файлов; MCP policy = config; один multi-agent workflow.

---

### 8.5 Активация шаблонов и скиллов (P2)

**Адресует:** issues #15, #11, #10

**Действия:**

1. **Заполнить `templates/`** (issue #15):
   - `templates/nextjs/` — скопировать runnable каркас из `sandbox/template-nextjs/` (который уже функционален)
   - `templates/telegram/` — скопировать каркас из `sandbox/template-telegram/`
   - `templates/scraping/` — скопировать каркас из `sandbox/template-scraping/`
   - Каждый шаблон должен содержать `README.md`, `.env.example`, минимальный рабочий код

2. **Зарегистрировать скиллы** (issue #11):
   - Добавить в `ACTIVE_SKILLS.md`:
     - `writing-skills` → `configs/skills/superpowers/writing-skills/SKILL.md`
     - `using-superpowers` → `configs/skills/superpowers/using-superpowers/SKILL.md`

3. **Ретировать устаревший аудит** (issue #10):
   - Добавить в заголовок `SYSTEM_AUDIT_REPORT_2026-02-15.md`:
     ```markdown
     > ⚠️ **SUPERSEDED** — этот отчёт заменён [SYSTEM_AUDIT_REPORT_2026-02-22.md](./SYSTEM_AUDIT_REPORT_2026-02-22.md)
     ```

**Критерий успеха:** `templates/` содержит 4 директории (design, nextjs, telegram, scraping) с runnable-контентом; `ACTIVE_SKILLS.md` содержит ≥20 скиллов; предыдущий аудит помечен superseded.

---

### 8.6 Укрепление безопасности (P0–P1)

**Адресует:** security risks #1–#6

**Действия:**

1. **Ротация секретов** (Sec #1, P0):
   - Немедленно сротировать все API-ключи, обнаруженные в plaintext MCP-конфигах
   - Внедрить использование OS keychain или secret manager (например, `op` от 1Password CLI, `gh secret`)
   - Задокументировать rotation schedule в `docs/guides/SECURITY_POLICY.md`

2. **Создать `.gitignore`** (Sec #2, P1):
   - См. раздел 8.2; убедиться, что `.env` включён в `.gitignore`
   - Провести audit `.env` — убедиться, что все переменные имеют placeholder в `.env.example`

3. **Санировать пути** (Sec #3, P1):
   - В `trace_collector.py` заменить абсолютный путь на относительный:
     ```python
     # Было: /Users/username/antigravity-core/logs/...
     # Стало: Path(__file__).resolve().parent.parent.parent / "logs" / ...
     ```

4. **Сузить MCP allowlist** (Sec #4, P1):
   - Пересмотреть три директории в allowlist
   - Ограничить до `workspace root` + конкретных поддиректорий
   - Добавить deny-patterns для sensitive-файлов

5. **Enforcement для SECURITY_RULES** (Sec #5, P2):
   - Выбрать 3 наиболее критичных правила из `SECURITY_RULES.md`
   - Реализовать как lint checks или pre-commit hooks

6. **Политика ротации для adapters** (Sec #6, P2):
   - Добавить в `SECURITY_POLICY.md` раздел о ротации env-переменных для optional adapters
   - Определить rotation period (рекомендуется ≤ 90 дней)

**Критерий успеха:** Все API-ключи сротированы; `.gitignore` в корне; `trace_collector.py` не содержит абсолютных путей; MCP allowlist → ≤ 2 директории; ≥ 3 security rules с automated enforcement.

---

## 9) Приоритизированный план внедрения

### Фаза 0 — Экстренные меры (0–2 дня)

**Цель:** Устранить P0-риски безопасности и критичные конфигурационные конфликты.

| # | Задача | Issues | Владелец (hint) | Зависимости | Критерий успеха |
|---|--------|--------|-----------------|-------------|-----------------|
| 0.1 | Ротация всех API-ключей в MCP-конфигах | Sec #1 | DevOps / Lead | Нет | Все ключи новые; старые revoked |
| 0.2 | Создать `.gitignore` в корне workspace | Sec #2, #5 | Any dev | Нет | `.gitignore` коммитнут; `.env`, `test_venv/`, `.pytest_cache/`, `logs/` в ignore-list |
| 0.3 | Удалить `test_venv/`, `.pytest_cache/`, `logs/`, `QWEN.md` | #5 | Any dev | 0.2 | `ls` корня содержит только каноничные файлы |
| 0.4 | Создать единый `model_config.yaml` с тировой дифференциацией | #1, #8 | Architect | Нет | Единый canonical конфиг; quality/reasoning содержат paid-модели |
| 0.5 | Пометить `model_routing.json`, `model_providers.json` как deprecated | #1 | Architect | 0.4 | Header deprecated в обоих файлах |
| 0.6 | Аудит `.env` — выровнять с `.env.example` | Sec #2 | Lead | 0.2 | Все переменные из `.env` имеют placeholder в `.env.example` |

### Фаза 1 — Стабилизация (3–7 дней)

**Цель:** Устранить P1-проблемы governance, observability и MCP.

| # | Задача | Issues | Владелец (hint) | Зависимости | Критерий успеха |
|---|--------|--------|-----------------|-------------|-----------------|
| 1.1 | Мигрировать `trace_collector.py` на trace schema v2 | #3, #9 | Backend dev | Нет | Collector использует v2; real traces генерируются |
| 1.2 | Удалить hardcoded path из `trace_collector.py` | Sec #3 | Backend dev | Нет | Нет абсолютных путей в коде |
| 1.3 | Ретировать `trace_schema.json` v1 (deprecated header) | #3 | Backend dev | 1.1 | v1 помечена deprecated |
| 1.4 | Консолидировать DoD → единый `DEFINITION_OF_DONE.md` | #6 | Architect | Нет | `grep -r "DoD"` → один canonical файл |
| 1.5 | Обновить `RULES.md` reading order (+2 стандарта) | #16 | Architect | Нет | `RULES.md` содержит 9 rule-файлов |
| 1.6 | Выровнять MCP policy с `mcp_profiles.json` | #4 | Architect | Нет | Policy = config для core profile |
| 1.7 | Обновить `TASK_ROUTING.md` — удалить stale model names | #7 | Architect | 0.4 | Все модели в TASK_ROUTING существуют в canonical config |
| 1.8 | Добавить `configs/skills/` в `WORKSPACE_STANDARD` | #12 | Architect | Нет | Каноническое дерево содержит skills/ |
| 1.9 | Объединить workflows v2 и v3 | #14 | Architect | Нет | Один workflow с параметром cost_strategy |
| 1.10 | Сузить MCP filesystem allowlist | Sec #4 | DevOps | Нет | Allowlist ≤ 2 директории |
| 1.11 | Определить quality gate для Ralph Loop | #13 | Backend dev | 1.1 | Документированный quality gate; тестовый прогон с ≥2 итерациями |

### Фаза 2 — Развитие (1–3 недели)

**Цель:** Устранить P2-issues; Активировать dormant capabilities.

| # | Задача | Issues | Владелец (hint) | Зависимости | Критерий успеха |
|---|--------|--------|-----------------|-------------|-----------------|
| 2.1 | Заполнить `templates/` из sandbox/ каркасов | #15 | Any dev | Нет | 4 директории с runnable-шаблонами |
| 2.2 | Зарегистрировать writing-skills, using-superpowers в ACTIVE_SKILLS | #11 | Any dev | Нет | ≥20 скиллов в ACTIVE_SKILLS.md |
| 2.3 | Пометить аудит 2026-02-15 как superseded | #10 | Any dev | Нет | Заголовок с ⚠️ SUPERSEDED |
| 2.4 | Исправить notes drift в model_routing.json | #2 | Any dev | 0.4 | Notes соответствуют маппингу (или файл deprecated) |
| 2.5 | Внедрить enforcement для SECURITY_RULES | Sec #5 | DevOps | Нет | ≥3 правила с automated checks |
| 2.6 | Документировать rotation policy для adapters | Sec #6 | DevOps | Нет | Раздел в SECURITY_POLICY.md |
| 2.7 | Создать `scripts/validate_workspace.sh` | #5 | Any dev | 0.3 | Скрипт проходит в CI; ловит нарушения |
| 2.8 | Внедрить cross-reference validation (CI step) | #4, #7, #11, #12 | DevOps | Фаза 1 | Model names, skills, structure проверяются автоматически |

---

## 10) Метрики успеха

| Метрика (KPI) | Текущее значение | Целевое по итогам Фазы 0 | Целевое по итогам Фазы 1 | Целевое по итогам Фазы 2 |
|---------------|-----------------|--------------------------|--------------------------|--------------------------|
| **Количество конфигов маршрутизации** (Config Divergence Count) | 3 независимых конфига | 1 canonical + 2 deprecated | 1 canonical; deprecated удалены | 1 canonical |
| **Тировая дифференциация** (Tier Differentiation) | 0% — все тиры = free | 100% — quality/reasoning содержат paid | 100% | 100% |
| **Противоречия между policy и config** (Contradiction Count) | 7 прямых противоречий | 3 (routing-related resolved) | 0 | 0 |
| **Trace Coverage** (доля реальных trace-записей) | 0% (только тестовые данные) | 0% (фокус на routing) | ≥ 50% операций фиксируются | ≥ 80% операций фиксируются |
| **Ralph Loop Operational** | Нет (max iteration=1) | Нет (фокус на routing) | Да (≥2 итерации на тестовой задаче) | Да (production-ready) |
| **Workspace Compliance** (соответствие стандарту) | ~70% (5+ нарушений) | 95% (unauthorised dirs удалены) | 100% | 100% + automated validation |
| **Template Readiness** (доля заполненных шаблонов) | 25% (1 из 4 директорий) | 25% | 25% | 100% (4/4 с runnable apps) |
| **Skills Registration** (доля зарегистрированных скиллов) | ~89% (18/≥20 в ACTIVE_SKILLS) | ~89% | ~89% | 100% |
| **Security Posture Score** | LOW — plaintext secrets, no .gitignore, broad allowlist | MEDIUM — keys rotated, .gitignore created | HIGH — paths sanitized, allowlist narrowed | HIGH+ — enforcement automated |
| **DoD Sources** (количество мест с определением DoD) | 3 | 3 (фокус на routing) | 1 canonical | 1 canonical |
| **RULES.md Completeness** (% rule-файлов в reading order) | ~78% (7/9) | ~78% | 100% (9/9) | 100% |
| **Stale Artifact Count** (устаревшие артефакты) | ≥2 (аудит 2026-02-15, QWEN.md) | 1 (QWEN.md удалён) | 0 | 0 |

---

> **Подготовлено:** 2026-02-22  
> **Следующий плановый аудит:** рекомендуется после завершения Фазы 1 (через ~7 дней)  
> **Предыдущий аудит:** [SYSTEM_AUDIT_REPORT_2026-02-15.md](./SYSTEM_AUDIT_REPORT_2026-02-15.md) — SUPERSEDED
