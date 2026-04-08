# WBS: Unified Agent Registry Architecture (v3)

## Обзор Фаз (Phase Overview)
- **Phase 1: Foundation (Этап 1)** — Создание файловой структуры, канонических схем и базовых документов (docs/agent-system/).
- **Phase 2: Core Registry (Этап 2)** — Наполнение реестра: 12 базовых агентов, 10 атомарных навыков.
- **Phase 3: Runtime Adapters (Этап 3)** — Настройка маппинга для `antigravity` и `hermes` адаптеров.
- **Phase 4: Workflows & Tooling (Этапы 4-6)** — Добавление рабочих процессов, реализация линтера реестра и создание скриптов импорта внешних пакетов.

---

## Граф Зависимостей (Dependency Graph)

```mermaid
graph TD
    %% Phase 1
    P1_STRUCT[SYS-01: FS Structure] --> P1_SCHEMA[SYS-02: Base Schemas]
    P1_SCHEMA --> P1_DOCS[SYS-03: System Docs]
    
    %% Phase 2
    P1_SCHEMA --> P2_SKILLS[REG-01: Core Skills]
    P1_SCHEMA --> P2_AGENTS[REG-02: Core Agents]
    P2_SKILLS --> P2_AGENTS
    
    %% Phase 3
    P2_SKILLS --> P3_ADP[ADP-01: Adapters Setup]
    P2_AGENTS --> P3_ADP
    
    %% Phase 4
    P3_ADP --> P4_WF[WF-01: Initial Workflows]
    P4_WF --> P4_LINT[TOOL-01: Validation Linter]
    P4_LINT --> P4_IMPORT[TOOL-02: External Importers]
```

---

## Детальный список задач (WBS)

### Phase 1: Foundation
- [x] **[SYS-01] Инициализация структуры директорий**
  - **Goal**: Создать базовые папки `configs/registry`, `configs/adapters`, `configs/schemas`, `docs/agent-system/`
  - **Input**: Unified Agent Registry Architecture
  - **Output**: FS directories
  - **Verification**: `find configs/registry` success
  - **Dependencies**: None

- [x] **[SYS-02] Внедрение канонических схем**
  - **Goal**: Сохранить `agent.schema.yaml`, `workflow.schema.yaml` и подготовить `skill.schema.yaml`
  - **Input**: Схемы из предыдущего этапа
  - **Output**: Файлы в `configs/schemas/`
  - **Verification**: Валидация JSON schema синтаксиса
  - **Dependencies**: [SYS-01]

- [x] **[SYS-03] Документация системы**
  - **Goal**: Написать `architecture.md`, `conventions.md`, `lifecycle.md`, `qa.md`, `troubleshooting.md`
  - **Input**: Требования п. 11 (Обязательные документы)
  - **Output**: Файлы в `docs/agent-system/`
  - **Verification**: Наличие файлов с заполненной markdown-структурой
  - **Dependencies**: [SYS-02]

### Phase 2: Core Registry
- [x] **[REG-01] Наполнение базовых навыков (10 Skills)**
  - **Goal**: Создать YAML файлы для 10 стартовых skills (например, `analyze-repository`, `score-integration-fit`)
  - **Input**: Требования п. 10
  - **Output**: Файлы в `configs/registry/skills/`
  - **Verification**: `ls -1 configs/registry/skills | wc -l` выдаёт 10
  - **Dependencies**: [SYS-02]

- [x] **[REG-02] Наполнение базовых агентов (12 Agents)**
  - **Goal**: Создать AGENT.md профили для 12 агентов (Core, Research, Architecture, Execution, Review)
  - **Input**: Требования п. 9 и шаблон `AGENT.md`
  - **Output**: Файлы в `configs/registry/agents/`
  - **Verification**: `ls -1 configs/registry/agents | wc -l` выдаёт 12
  - **Dependencies**: [SYS-02], [REG-01]

### Phase 3: Runtime Adapters
- [x] **[ADP-01] Настройка адаптеров Antigravity и Hermes**
  - **Goal**: Создать `agent-map.yaml` и `skill-map.yaml` в обеих директориях адаптеров
  - **Input**: Архитектурные требования п. 7
  - **Output**: Файлы в `configs/adapters/antigravity/` и `configs/adapters/hermes/`
  - **Verification**: Проверка корректности синтаксиса YAML-маппингов
  - **Dependencies**: [REG-01], [REG-02]

### Phase 4: Workflows & Tooling
- [x] **[WF-01] Внедрение 3 базовых Workflows**
  - **Goal**: Объявить `repo-scout-to-shortlist`, `brief-to-system-design`, `pdf-to-estimate`
  - **Input**: Требования п. 13 (Этап 4)
  - **Output**: Файлы в `configs/registry/workflows/`
  - **Verification**: Валидация файлов по `workflow.schema.yaml`
  - **Dependencies**: [ADP-01]

- [x] **[TOOL-01] Разработка Registration Linter**
  - **Goal**: Написать Python/Node скрипт для валидации агентов и флоу по их схемам
  - **Input**: Схемы `configs/schemas/`
  - **Output**: Скрипт в `sandbox/registry-lint/`
  - **Verification**: Запуск линтера без ошибок на существующих данных
  - **Dependencies**: [WF-01]

- [x] **[TOOL-02] Написание импортёров внешних пакетов**
  - **Goal**: Утилиты для миграции из `mergisi/awesome-openclaw-agents`, `wshobson/agents` в канонический формат
  - **Input**: Внешние репозитории (п. 1 изначального брифа)
  - **Output**: Скрипты в `sandbox/importers/`
  - **Verification**: Успешный тестовый прогон парсинга одного стороннего SOUL.md
  - **Dependencies**: [TOOL-01]

---

## Стратегия выполнения (Execution Strategy)
- **Sequential**: Phase 1 (документация и схемы) являются строгим блокером для всего остального. Выполнять последовательно.
- **Parallel Suggestions**: Создание 12 агентов [REG-02] и 10 навыков [REG-01] может выполняться параллельно через мультиагентный вызов для ускорения процесса (задача `dispatching-parallel-agents`). Скрипты для линтера и импортёров (Phase 4) также можно писать независимо после утверждения структур.
