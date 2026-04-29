# TASK_BLUEPRINT_INSTRUCTIONS_2026-02-22

Назначение: инструкция для AI-агентов, как быстро и системно выбирать **самую эффективную архитектуру, стек, правила, скиллы, источники и репозитории** под конкретную задачу в Antigravity.

Цель:
- максимальная скорость
- максимальная бесплатность
- минимальный drift
- высокая воспроизводимость

## Когда использовать

Использовать перед стартом любой задачи `C2+`, а также для `C1`, если:
- задача затрагивает несколько репозиториев
- есть архитектурная неопределенность
- нужен оптимальный free-first план

## Что считать “эффективным blueprint”

Эффективный blueprint — это не просто стек.
Это связка:
- архитектура исполнения (`fast|quality|swarm|neo|polyglot`) + optional guided mode `/bootstrap`
- роли моделей и агентов
- стек и runtime
- набор правил и скиллов
- источники контекста
- shortlist репозиториев
- меры проверки и снижения риска

## Канонический процесс выбора (коротко)

1. Классифицируй задачу (`T1..T7`, `C1..C5`)
2. Загрузить обязательные правила
3. Спросить память:
   - `build-memory` (лучшие комбинации)
   - `repo-catalog` (быстрая навигация и alias)
4. Построить 2-3 варианта blueprint
5. Посчитать score
6. Выбрать `primary` + `fallback`
7. Выпустить `Task Blueprint` (JSON + RU summary)

## Обязательные источники при выборе

### 1) Governance / Rules
- `RULES.md`
- `configs/rules/WORKSPACE_STANDARD.md`
- `configs/rules/AGENT_ONLY.md`
- `configs/rules/TASK_ROUTING.md`
- `configs/rules/SECURITY_RULES.md`

### 2) Memory Layers
- `.agent/memory/build-library/indexes/best_library_snapshot.json`
- `.agent/memory/build-library/indexes/global_index.json`
- `.agent/memory/repos-catalog/indexes/navigation_shortcuts.json`
- `.agent/memory/repos-catalog/indexes/repos_index.json`
- `.agent/memory/memory.jsonl` (runtime memory)

### 3) Skills / Workflows
- `.agent/skills/*`
- `.agent/workflows/task-blueprint-selection.md`
- `.agent/workflows/multi-agent-routing-v3-free-first.md` (если `/neo`)
- `.agent/workflows/polyglot-autoevo-routing.md` (если `/polyglot` или multi-language lanes)
- `.agent/workflows/project-bootstrap-guided.md` (если новый проект / `/bootstrap`)
- `.agent/workflows/ralph-loop.md`
- `.agent/workflows/drift-validator.md`
- `.agent/workflows/self-learning-retro.md`

## Быстрые команды (готовые)

### Обновить память репозиториев
```bash
python3 repos/packages/agent-os/scripts/repo_memory_catalog.py --json refresh --sync-memory
```

### Найти быстрые/бесплатные точки старта
```bash
python3 repos/packages/agent-os/scripts/repo_memory_catalog.py --json query --min-score 50 --limit 20
```

### Найти лучший build/combination по типу задачи
```bash
python3 repos/packages/agent-os/scripts/build_memory_library.py --json query --problem-type T3 --limit 10
```

### Разрешить alias репозитория
```bash
python3 repos/packages/agent-os/scripts/repo_memory_catalog.py --json resolve --alias pkg:aos
```

## Логика выбора архитектуры (decision policy)

### Выбирай `fast`
Если:
- `C1-C2`
- один репозиторий
- низкий риск регрессии
- важнее скорость, чем оптимальность

### Выбирай `quality`
Если:
- `C3`
- несколько файлов/интеграция
- нужна стабильность и review gate

### Выбирай `swarm`
Если:
- `C4-C5`
- кросс-доменная задача
- есть архитектурная и интеграционная сложность

### Выбирай `neo`
Если:
- нужен выбор между несколькими архитектурными решениями
- задача “исследовательская”, но с дальнейшей реализацией
- требуется консилиум + free-first execution map

### Выбирай `polyglot`
Если:
- задача выигрывает от разделения по языкам/слоям (например UI/API/automation)
- нужен fastest path через специализацию агентов по стеку
- нужно адаптировать best-of patterns из исследований и передавать по handoff-контракту

### Добавляй overlay `/bootstrap`
Если:
- создается новый проект с нуля
- нужен guided rollout до first run и admin baseline
- пользователь хочет контроль через checkpoint-подтверждения на каждом критичном шаге

## Логика выбора стека (pragmatic)

### Правило 1: Reuse > Rebuild
Сначала искать в памяти и локальных репозиториях:
- `repo-catalog` top entries
- `build-memory` validated/gold entries

### Правило 2: Existing Stack Wins
Если задача в существующем проекте:
- не менять стек без явной выгоды и diff-spec

### Правило 3: Free-first by default
Для новых задач:
- выбирать free-capable orchestration и бесплатные модели там, где это не вредит качеству

### Правило 4: Conflict-aware stack choice
Если источники правил конфликтуют (пример: Telegram stack):
- явно зафиксировать конфликт
- выбрать допущение
- выдать `diff-spec` предложение для будущей нормализации

## Логика выбора правил и скиллов

### Rules (минимальный эффективный набор)
Всегда:
- workspace / agent / routing / security

Добавлять по задаче:
- UI стандарты (`T6`)
- engineering standards (implementation-heavy)
- workflow standard (multi-step orchestration)

### Skills (только published)
Использовать только `.agent/skills/*`.
Если `TASK_ROUTING` ссылается на неопубликованный skill:
- пометить drift
- не подгружать “призрачный” skill

## Логика выбора источников и репозиториев

### Source ordering (для скорости)
1. локальные правила/конфиги
2. локальная память билдов
3. локальный каталог репозиториев (alias + score)
4. локальные docs/ki/patterns
5. конкретные репозитории
6. внешние источники (если разрешено)

### Repo selection policy
Blueprint должен вернуть:
- `primary_repo`
- `supporting_repos` (2-5)
- короткие алиасы для навигации
- обоснование выбора

Примеры быстрых alias (из текущего каталога):
- `pkg:aos` -> `repos/packages/agent-os`
- `mcp:srv` -> `repos/mcp/servers`
- `sk:aas` -> `repos/skills/antigravity-awesome-skills`
- `wf:aws` -> `repos/workflows/Antigravity-Workflow-System`

## Scoring (обязательно)

Используй `Task Blueprint Fit Score`:

`0.25*TaskMatch + 0.20*Speed + 0.20*FreeCoverage + 0.15*Stability + 0.10*Reusability + 0.10*OperationalSimplicity`

Шкалы `0-10`, итог `0-100`.

### Интерпретация
- `>= 80`: strong candidate (можно брать как primary)
- `65-79`: acceptable fallback / depends on constraints
- `< 65`: только lab/эксперимент или узкоспециализированный случай

## Что должен вернуть агент (обязательный результат)

1. Короткое RU summary
2. JSON по контракту:
- `configs/tooling/task_blueprint_contract.json`
3. `Primary + Fallback` blueprint
4. Список правил и скиллов для загрузки
5. Repo shortlist с alias
6. Risk register
7. План действий с шагами и проверками

## Пример использования (prompt style)

Пример запроса агенту:

```text
Собери Task Blueprint для задачи:
"Нужно быстро и бесплатно сделать C3 фичу для Telegram mini app с безопасной оплатой и минимальным риском регрессии"

Требования:
- free-first
- срок 1 день
- использовать существующие репозитории и скиллы где возможно
- выдать primary/fallback blueprint + repo aliases + rules/skills list + action plan
```

## Антипаттерны (избегать)

- Выбор стека до triage и без memory query
- Загрузка слишком большого числа skills “на всякий случай”
- Игнорирование конфликтов правил
- Длинные пути без alias в крупных планах
- Один агент делает планирование + реализацию + ревью для `C4+`
