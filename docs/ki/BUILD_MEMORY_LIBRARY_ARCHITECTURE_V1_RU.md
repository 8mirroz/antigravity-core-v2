# BUILD_MEMORY_LIBRARY_ARCHITECTURE_V1_RU

Дата: 2026-02-22  
Статус: V1 foundation  
Назначение: память лучших билдов / сочетаний настроек / алгоритмов для всех агентов Antigravity

## 1. Зачем это нужно

Сейчас знания о том, какие multi-agent build'ы реально работают лучше, часто остаются:
- в отдельных workflow-файлах,
- в KI-заметках,
- в локальной памяти агента,
- в голове оператора.

Это создает повторные эксперименты и drift в архитектурных решениях.

Нужна отдельная **библиотека лучших решений**:
- с разделением на `global` и `project` уровень,
- с метриками и evidence,
- с понятным lifecycle (`candidate` -> `validated` -> `gold`),
- с быстрым поиском для планирующих и исполняющих агентов.

## 2. Архитектура памяти (Layered Memory)

### 2.1 Уровни памяти

1. `Runtime Memory` (оперативная)
- файл: `.agent/memory/memory.jsonl`
- используется текущим `MemoryStore` (`repos/packages/agent-os/src/agent_os/memory_store.py`)
- хороша для краткоживущих фактов и межшаговой памяти

2. `Build Memory Library` (долгоживущая библиотека решений)
- директория: `.agent/memory/build-library/`
- хранит нормализованные записи про build'ы/комбинации/алгоритмы
- источник знаний для всех агентов и workflow

3. `Human-readable Knowledge`
- `docs/ki/` и `docs/patterns/`
- объясняет “почему” и “как”
- содержит ретро, паттерны и анти-паттерны

### 2.2 Почему layered memory лучше

- `JSONL runtime memory` быстро записывается, но плохо подходит для ранжирования лучших build'ов.
- `Build library` поддерживает индексирование, scoring и lifecycle записей.
- `KI + patterns` дают объяснимость и повторное использование людьми и агентами.

## 3. Что хранится в Build Memory Library

Одна запись = один проверенный вариант:
- build
- combo (сочетание моделей/роутинга/петель/настроек)
- algorithm
- playbook
- routing-profile

Запись должна содержать:
- контекст (scope, project, типы задач)
- состав (модели, роли, настройки)
- алгоритм (workflow/strategy)
- evidence (sample size, success/flake/tool success)
- scoring
- provenance (кто/когда/откуда)
- ссылки на trace/KI/patterns

## 4. Global vs Project память

### Global (`scope=global`)
Для лучших решений, которые можно переносить между проектами:
- free-first routing combo
- bounded Ralph loop policy
- reviewer lane patterns
- safe triage / planning playbooks

### Project (`scope=project`)
Для локальных оптимизаций конкретного проекта:
- MCP profile tweaks
- context discipline rules для конкретного репо
- working combos для конкретного стека (например, Telegram/Next.js/data scraping)

Правило выбора при query:
1. Сначала `project` scope (если есть `project_slug`)
2. Потом `global` scope
3. Потом fallback в `docs/ki` / `docs/patterns`

## 5. Оптимизация под всех агентов (Global + Project Environment)

### Planner / Architect агенты
Им нужен быстрый доступ к:
- топовым build'ам по типу задачи (`T1..T7`)
- routing profiles с высокими score
- anti-patterns и условия эскалации

### Mid-tier Orchestrator
Им нужен доступ к:
- рабочим combos моделей и ролей
- stop conditions Ralph loop
- метрикам по успеху и стоимости

### Free worker агенты
Им нужен минимальный слой:
- конкретные playbooks
- шаблоны шагов
- проверенные настройки и ограничения

## 6. Lifecycle записи (Governance)

Статусы:
- `candidate`: есть идея/первые результаты
- `validated`: есть evidence и повторяемость
- `gold`: стабильно лучший вариант в нескольких задачах/проектах
- `deprecated`: устарел или проигрывает новому варианту

Рекомендация promotion:
- `candidate -> validated`: минимум 5-10 кейсов + trace evidence
- `validated -> gold`: устойчиво лучше альтернатив + низкий flake rate

## 7. Источники score и evidence

Основные источники:
- `configs/tooling/trace_schema.json`
- `docs/ki/METRICS_DASHBOARD_V1_RU.md`
- `docs/patterns/KI_CAPTURE_TEMPLATE.md`
- `docs/patterns/PATTERN_TEMPLATE.md`

Ключевые метрики:
- Pass Rate
- Tool Success Rate
- Flake Rate
- Ralph Best-of-N Uplift
- Escalation Rate
- KI Capture Rate

## 8. Реализованная основа (V1)

Создано:
- `.agent/memory/build-library/` (структура библиотеки)
- `configs/tooling/build_memory_entry_schema.json`
- `configs/tooling/build_memory_index_schema.json`
- `repos/packages/agent-os/scripts/build_memory_library.py`

Скрипт умеет:
- `init` (инициализация структуры)
- `register` (добавление записи)
- `rebuild-index` (пересборка индексов)
- `query` (поиск по тегам/тексту/типу задач/score)
- `sync-memory-store` (экспорт top entries в `.agent/memory/memory.jsonl`)

## 9. Рекомендованный поток использования

1. После успешной C3+ задачи:
- `self-learning-retro` создает KI/паттерн

2. Orchestrator/Operator:
- оформляет build/combo entry в `build-library`

3. Система:
- `rebuild-index`
- `sync-memory-store` (top N)

4. Новый агент/сессия:
- query project scope -> query global scope -> fallback to KI/patterns

## 10. Ограничения V1

- Нет семантического поиска (пока keyword + metadata)
- Нет автоматического score ingestion из trace (пока ручное/полуручное заполнение)
- Нет policy enforcement на promotion статусов (только governance рекомендации)

## 11. Следующие шаги (V2)

1. Автоматический ingest из `AGENT_OS_TRACE_FILE`
2. Автообновление score по rolling window
3. Policy-validator для promotion в `gold`
4. Query API/adapter для прямого использования в `MemoryStore` и workflow'ах

