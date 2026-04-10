# POLYGLOT_GLOBAL_ACCELERATION_REPORT_2026-02-22

## Цель

Добавить в глобальную систему Antigravity polyglot-слой, который ускоряет выполнение задач за счет:
- разделения подзадач по языкам программирования и инженерным принципам,
- координации через mid-tier orchestrator,
- использования бесплатных моделей как рабочего роя,
- переиспользования лучших решений из исследований и внутренней памяти,
- постоянной самооптимизации через trace/metrics/build-memory.

## Что добавлено

### 1) Polyglot execution matrix
- `configs/tooling/polyglot_execution_matrix.json`

Содержит:
- language policy (RU/EN + code language policy)
- роли моделей (`architect_judge`, `mid_orchestrator`, `free_workers`, `reviewer_gate`)
- инженерные принципы (`imp-fast`, `mod-contract`, `evt-pipe`, `df-bench`)
- language lanes (`py-svc`, `ts-ui`, `go-conc`, `rs-core`, `sh-glue`)
- scoring weights, penalties/bonuses
- протокол `copy-adapt-verify`
- shortcuts/aliases для скорости навигации
- self-optimization loop и пороги promotion

### 2) Handoff contract для межагентной передачи
- `configs/tooling/polyglot_handoff_contract.json`

Это машинный контракт для передачи между агентами (особенно между разными языками/ролями):
- нормализованная задача
- выбранный lane + principle + role
- source patterns и адаптация
- acceptance и benchmarks
- budgets и trace refs
- цели захвата в память

### 3) Workflow polyglot-orchestration
- `.agent/workflows/polyglot-autoevo-routing.md`

Workflow задает алгоритм:
- `kernel extraction -> lane generation -> council decision -> handoff packets -> bounded execution -> memory capture`

## Архитектура ускорения (как это работает)

### Базовый принцип
Не один агент “думает обо всем”, а система:
1. выделяет **ядро задачи** (algorithm kernel),
2. делит ее на **специализированные lane-подзадачи**,
3. назначает **лучший язык + принцип** на каждый lane,
4. передает стандартизированный handoff следующему агенту,
5. сохраняет успешную комбинацию в build-memory для будущих задач.

### Роли (рекомендуемая модель управления)
- `AJ` (Architect Judge): выбирает оптимальную архитектуру/разделение
- `MO` (Mid Orchestrator): управляет очередностью, чекпоинтами и handoff
- `FW` (Free Workers): выполняют реализацию по lane-специализации
- `RG` (Reviewer Gate): проверяет совместимость и качество на границах

### Почему это быстрее
- Параллельность по lane, а не только по файлам
- Сильная специализация языка под тип подзадачи
- Меньше потерь контекста за счет handoff contract
- Переиспользование готовых паттернов вместо повторного изобретения

## Когда включать polyglot слой

Включать `polyglot-autoevo-routing`, если:
- задача `C3+` и есть естественное разделение по слоям (UI/API/automation/data)
- нужна сравнительная оценка разных стеков/языков
- нужно быстро собрать лучшее решение из исследований и адаптировать
- есть цель ускорить delivery параллельной реализацией разными агентами

Не включать, если:
- `C1-C2` и достаточно одного стека
- нет выгоды от межъязыкового разделения (overhead handoff > выигрыш)

## Рекомендуемая последовательность применения

### В составе задачи (общий pipeline)
1. `repo-memory-refresh`
2. `drift-validator`
3. `triage`
4. `task-blueprint-selection`
5. `polyglot-autoevo-routing` (если сработал trigger или `/polyglot`)
6. `multi-agent-routing-v3-free-first` (для consilium/neo сценариев)
7. `swarm-review`
8. `self-learning-retro`
9. `build-memory-capture`

### Ralph loop policy (bounded)
- `C1-C2`: off
- `C3`: `2-3` (только на рискованных шагах)
- `C4-C5`: `3-5` (только на архитектурно критичных lane)

## Логика выбора языка/принципа (быстро)

### `py-svc` (Python)
Использовать для:
- automation / research / backend glue / quick API
- fast implementation и high free-model productivity

### `ts-ui` (TypeScript)
Использовать для:
- UI/web/product surface
- shared contracts и frontend velocity

### `go-conc` (Go)
Использовать для:
- concurrency-heavy backend, runtime simplicity, stable services

### `rs-core` (Rust)
Использовать для:
- perf-critical core или safety-critical low-level module
- только когда есть реальный выигрыш vs overhead

### `sh-glue` (Shell)
Использовать для:
- orchestration glue, developer automation, wrappers
- обязательно с idempotency и dry-run notes

### Принципы
- `imp-fast`: быстрые патчи и glue (не затягивать в долгую архитектуру)
- `mod-contract`: дефолт для multi-agent/multi-language задач
- `evt-pipe`: автоматизация и agent orchestration
- `df-bench`: когда решение выбирается по измеримым метрикам

## Copy-Adapt-Verify (безопасное переиспользование лучших решений)

Разрешено копировать/адаптировать:
- архитектурные паттерны
- workflow-алгоритмы
- интерфейсные контракты
- тестовые стратегии
- короткие идиомы с атрибуцией

Обязательно:
- ссылка на источник + ref (commit/tag/date)
- состояние license review
- notes по адаптации
- проверка/бенчмарк до promotion в память

Запрещено:
- слепое копирование больших кусков кода
- перенос секретов/ключей
- внедрение без валидации

## Что улучшать дальше (авторазвитие)

1. Авто-ingest из `AGENT_OS_TRACE_FILE` в polyglot score updates
2. Авто-генерация `polyglot_handoff_packet` CLI из контракта
3. Promotion policy (`candidate -> validated -> gold`) по lane-combinations
4. Авто-подсказки выбора `/polyglot` прямо из `task-blueprint-selection`
5. Benchmark registry по языкам/стекам для типовых T-задач
