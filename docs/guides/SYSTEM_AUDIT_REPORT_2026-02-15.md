# Комплексный аудит Antigravity Core (архитектура / алгоритмы / скиллы / правила / инструменты)

Дата: 2026-02-15  
Workspace: `~/antigravity-core`

## 0) TL;DR (самое важное)

1) **P0 Security:** в локальных конфигурациях инструментов обнаружены **секреты в открытом виде** (API keys / tokens) — нужно **срочно ротировать** и перевести на env/Keychain.  
2) **P0 Runtime drift:** `repos/packages/design-system` заявляет `requires-python >= 3.10`, но стандартные скрипты запускаются системным `python3 (3.9.6)` → риск “у меня работает / у тебя нет”.  
3) **P1 Skills drift:** `configs/skills/ACTIVE_SKILLS.md` содержит 9 слагов, которых нет ни в workflow-скиллах, ни в skill packs, ни в `configs/skills/*`.  
4) **P1 MCP wiring:** MCP-сервера и “adaptive sources” описаны, но фактически **не зафиксирован минимальный набор**, отсутствует “bootstrap” и единый канонический конфиг.  
5) **P2 Templates:** `templates/nextjs`, `templates/telegram`, `templates/scraping` практически пустые → низкая скорость запуска коммерческих проектов.

В рамках аудита я также **починил quality gate** дизайн‑системы: `./scripts/run_quality_checks.sh` теперь проходит без установки `pytest` (см. `repos/packages/design-system/tests/test_pinterest_integration.py`).

---

## 1) Область аудита и методика

### Что проверял
- Governance: `configs/rules/*`, `RULES.md`, `AGENT_TERMINAL_RULES.md`, DoD.
- Skills: `configs/skills/*`, workflow skills (`repos/workflows/Antigravity-Workflow-System/.agent/skills/*`), skill packs (`repos/skills/*/skills/*`), Active set.
- Tooling/MCP: `configs/tooling/*`, локальные клиентские конфиги (`~/.codex/config.toml`, `~/.gemini/antigravity/mcp_config.json`).
- Production assets: `repos/packages/design-system` (алгоритмы, CLI, тесты, quality gate), `templates/*`, `sandbox/*`.

### Как оценивал
- **Риски** (P0–P2): вероятность × ущерб.
- **Зрелость** (1–5): предсказуемость, воспроизводимость, покрытие quality gates, ясность контрактов.

> В отчете намеренно **не вставляю значения секретов**. Но сами файлы, где они присутствуют, перечислены.

---

## 2) Архитектура системы (как это “должно работать”)

### 2.1 Канонический контур управления (governance)

Источник истины по правилам:
- `configs/rules/WORKSPACE_STANDARD.md` (структура, запреты, DoD, философия)
- `configs/rules/AGENT_ONLY.md` (машинные директивы: discovery, placement, запреты)
- `configs/rules/BUILD_PROFILE.md` + `configs/rules/GLOBAL_RULE_RU.md` (коммерческий профиль и приоритеты)
- `configs/rules/TASK_ROUTING.md` (алгоритм маршрутизации задач: T‑type × C‑level)

Целевой поток:
`Запрос → классификация (T/C) → подбор правил/скиллов/инструментов → работа в sandbox → валидация → promotion в repos → фиксация знаний в docs (ki/adr)`

### 2.2 Основные подсистемы

1) **Design System Engine (Python)**: `repos/packages/design-system`
   - Offline knowledge base (`data/*.csv`)
   - BM25‑поиск по доменам (`src/antigravity_design_system/core.py`)
   - Генератор `MASTER + page overrides` (`src/antigravity_design_system/design_system.py`)
   - “Adaptive” слой источников (`src/antigravity_design_system/adaptive_system.py`) — сейчас в основном stub/sim.
   - Quality gate: `tests/*` + `src/antigravity_design_system/debug_audit.py`

2) **Skills system**
   - “Активный набор”: `configs/skills/ACTIVE_SKILLS.md`
   - Локальные скиллы: `configs/skills/*/SKILL.md`
   - Workflow skills: `repos/workflows/Antigravity-Workflow-System/.agent/skills/*`
   - Skill packs: `repos/skills/antigravity-skills`, `repos/skills/antigravity-awesome-skills`

3) **MCP ecosystem**
   - Каталоги/исходники MCP: `repos/mcp/*`
   - Клиентские конфиги MCP (локально): `~/.codex/config.toml`, `~/.gemini/antigravity/mcp_config.json`
   - Workspace пример: `configs/tooling/mcp_design_sources.json` + пример в design-system: `repos/packages/design-system/mcp_config.example.json`

4) **Templates / Sandbox**
   - `templates/*` как ускорители старта
   - `sandbox/*` как зона прототипов до promotion

---

## 3) Алгоритмы и логика (что реально реализовано)

### 3.1 Task routing
`configs/rules/TASK_ROUTING.md` хорошо задает матрицу, но это **только markdown‑политика**: нет валидации/исполнителя, который:
- проверяет “active skills set” на существование,
- гарантирует загрузку правильного набора MCP,
- “закрепляет” выбранный C‑level (например, в лог/отчет).

### 3.2 Design system search (BM25)
Файл: `repos/packages/design-system/src/antigravity_design_system/core.py`
- Плюсы: простой, автономный, повторяемый; данные лежат локально; домены и stacks расширяемы.
- Минусы/слабые места:
  - нет кеширования индексов → на каждый запрос перечитывание CSV и построение BM25 (нормально для маленьких CSV, но плохо масштабируется).
  - `detect_domain()` — эвристика “keyword in query”; возможна систематическая неверная классификация.
  - нет нормализации (синонимы/стемминг), нет контроля качества выдачи (кроме smoke cases).

### 3.3 Генерация MASTER + overrides
Файл: `repos/packages/design-system/src/antigravity_design_system/design_system.py`
- “Reasoning” берется из `data/ui-reasoning.csv` и применяется поверх результатов поиска.
- Overrides генерятся **эвристически** (через повторные поиски по доменам, без LLM).
- Риск: “интеллектуальные overrides” могут восприниматься как AI‑слой, хотя это детерминированные правила.

### 3.4 Adaptive sources (Stitch / 21st / MagicUI / Pinterest)
Файл: `repos/packages/design-system/src/antigravity_design_system/adaptive_system.py`
- Сейчас интеграции в основном заглушки: компоненты источников возвращаются как “симуляция”.
- `STITCH_FALLBACK_THRESHOLD` и quota‑логика **описаны**, но **не используются** для выбора источника.
- Конфиги источников расходятся по именам (пример: `magic_21st` vs “magic/magicui” в клиентских MCP конфигурациях).

---

## 4) Skills: фактическое состояние vs намерение

### 4.1 Drift active set
Файл: `configs/skills/ACTIVE_SKILLS.md` содержит 19 слагов.
Из них **9 не найдены** ни в:
- `repos/workflows/Antigravity-Workflow-System/.agent/skills/*`,
- `repos/skills/*/skills/*`,
- `configs/skills/*`.

Список отсутствующих (требует решения “переименовать / добавить / заменить”):
- `nextjs-expert`
- `react-expert`
- `telegram-bot-developer`
- `telegram-mini-app-expert`
- `tailwind-expert`
- `ui-designer`
- `test-engineer`
- `playwright-expert`
- `web-scraper`

### 4.2 Противоречия стандартам UI
Файл: `docs/rules/UI_STANDARDS.md` запрещает “emoji as icons”, но пример в `configs/skills/telegram-miniapp/SKILL.md` показывает табы с emoji‑иконками.
Нужен единый контракт: либо обновить стандарт, либо исправить примеры.

---

## 5) Tooling/MCP: слабые места

### 5.1 Секреты в конфиге (P0)
Локальные файлы конфигурации MCP содержат **секреты в открытом виде**:
- `~/.codex/config.toml` (например, API key в headers)
- `~/.gemini/antigravity/mcp_config.json` (tokens/API keys для внешних интеграций)

Риск: компрометация ключей при любом копировании, бэкапе, шаринге, логировании, скриншотах IDE.

**Минимальное исправление (сегодня):**
- срочная ротация всех ключей, которые когда-либо были в этих файлах;
- перенос секретов в env / Keychain / секрет‑менеджер;
- в конфиге оставить только `${ENV_VAR}`.

### 5.2 Нет “канонического минимального набора MCP”
Есть несколько источников правды (workspace configs, примеры в package, локальные конфиги в разных клиентах), но нет:
- “minimal set” (filesystem+git+fetch+memory) с четкими командами запуска;
- одного “golden config” в `docs/guides/*` и шаблона в `configs/tooling/*`.

---

## 6) Качество и воспроизводимость (DX)

### 6.1 Python version drift (P0/P1)
`repos/packages/design-system/pyproject.toml` требует `>=3.10`, но системный `python3` = `3.9.6`.
При этом `./scripts/run_quality_checks.sh` использует `python3` без проверки версии.

**Рекомендация:** стандартизировать Python (например, 3.12) и закрепить bootstrap/venv.

### 6.2 Templates (P2)
`templates/telegram` и `templates/scraping` пустые; `templates/nextjs` не содержит runnable starter.
Это бьет по цели “time‑to‑MVP <= 7 дней”.

### 6.3 Sandbox hygiene (P2)
В `sandbox/canonical-node-tool` присутствует `node_modules/` (37M на диске).  
Если workspace окажется под git — это мгновенно превратится в проблему.

---

## 7) Рейтинги зрелости (1–5)

| Область | Оценка | Комментарий |
|---|---:|---|
| Governance/Rules | 4 | Хороший каркас, четкая структура и приоритеты. Не хватает автоматизации исполнения. |
| Design System (offline engine) | 4 | Детерминированный поиск + генерация + аудит. Нужны кеши и четкий контракт версий Python. |
| Adaptive sources / MCP wiring | 2 | Концепт есть, но интеграция stub и конфиги расходятся. |
| Skills system | 2 | Сильные источники (workflow + packs), но active set невалиден и есть противоречия. |
| Templates | 1 | Структура есть, содержимого почти нет. |
| Документация (docs/*) | 3 | Есть KI/Guides/Reports, но нет “bootstrap” и “MCP minimal set”. |
| Quality gates / тесты | 3 → 4 | Базово хорошо, но была поломка test runner; сейчас исправлено. |
| Security posture (операционно) | 1 | Секреты в открытом виде в локальных конфиг‑файлах. |

---

## 8) Приоритизированные улучшения (варианты)

### P0 (сегодня, 0.5–2 часа)
1) **Ротация секретов** + перенос в env/Keychain; зачистка конфигов от “голых” ключей.  
2) **Python стандарт**: выбрать целевую версию (рекомендую 3.12) и зафиксировать bootstrap для `design-system`.  
3) **Свести MCP config в один “golden”** (хотя бы как doc+example без секретов).

### P1 (1–2 дня)
1) Валидатор active skills set:
   - читает `configs/skills/ACTIVE_SKILLS.md`,
   - проверяет наличие в `workflow skills` и/или `skill packs`,
   - предлагает near‑matches,
   - выводит отчет.  
2) Принять решение: “workflow skills — source of truth” или “skill packs — source of truth”, и привести `ACTIVE_SKILLS` в соответствие.
3) Нормализовать “adaptive sources”:
   - единые serverId/aliases,
   - реальная стратегия fallback (или честно пометить как stub в docs).

### P2 (1–2 недели)
1) Заполнить `templates/nextjs|telegram|scraping` runnable стартерами под DoD.  
2) Добавить кеширование индексов BM25 и fast‑path загрузки CSV (внутри `core.py`).  
3) Автоматизировать “Task Routing” (хотя бы как чек‑лист/скрипт, который фиксирует выбранный T/C и активирует нужные правила/скиллы).

---

## 9) Изменения, внесенные в рамках аудита

1) Привел `repos/packages/design-system/tests/test_pinterest_integration.py` к `unittest`‑формату, чтобы `./scripts/run_quality_checks.sh` проходил без `pytest`.

Проверка:
- `cd repos/packages/design-system && ./scripts/run_quality_checks.sh` → OK

