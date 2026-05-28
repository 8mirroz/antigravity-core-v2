# 🗺️ Карта Контуров Управления (Control Plane Map v4.0) 🧬⚡

Этот документ описывает архитектуру и взаимодействие управляющих контуров **Advanced Runtime Control Plane v4.0** в рамках платформы **Antigravity Core**.

---

## 🏛️ 1. Общая Архитектура Управления

Операционная система разработки Antigravity Core состоит из **семи взаимосвязанных контуров управления**, которые гарантируют безопасность, измеримость результатов и самообучение системы на основе каждой выполненной задачи:

```mermaid
graph TD
    A[Входящая Задача] --> B[1. Unified Router C1-C5]
    B --> C[2. Role Contract Governance]
    C --> D[3. Skill / Workflow Execution]
    D --> E[4. Memory Lifecycle Layer]
    D --> F[5. Design-System Knowledge Engine]
    E & F --> G[6. Trace-to-Metrics Learning Loop]
    G --> H[7. Zera Safe Evolution Protocol]
    H -->|Самообучение / Паттерны| E
    H -->|Патчи / Роутинг| B
```

---

## ⚙️ 2. Семь Контуров Управления

### 1️⃣ Контур 1: Маршрутизация Задач (Unified Router)
*   **Source of Truth:** [router.yaml](file:///Users/user/antigravity-core/configs/orchestrator/router.yaml)
*   **Назначение:** Классификация задач по шкале C1–C5 на основе объема изменений и риска, автоматическое распределение на тиры моделей (Fast / Quality / Swarm / Council) с контролем лимитов токенов и инструментов.

### 2️⃣ Контур 2: Границы Ответственности (Role Contract Governance)
*   **Source of Truth:** [role_contracts/](file:///Users/user/antigravity-core/configs/orchestrator/role_contracts/)
*   **Назначение:** Ограничение поведения агентов рамками статических YAML-контрактов. Валидатор `role_contract_checker.py` гарантирует отсутствие перекрытий обязанностей (например, запрет инженеру делать ревью своего же кода).

### 3️⃣ Контур 3: Самопроверка Документации (Docs-as-Code)
*   **Source of Truth:** [validate_docs_contracts.py](file:///Users/user/antigravity-core/scripts/validation/validate_docs_contracts.py)
*   **Назначение:** Сбор метрик структуры репозитория, автоматическое обновление счетчиков в `README.md`, обнаружение битых локальных ссылок и проверка регистра ADR-файлов перед любым слиянием кода.

### 4️⃣ Контур 4: Жизненный Цикл Памяти (Memory Lifecycle & Governance)
*   **Source of Truth:** [build_memory_library.py](file:///Users/user/antigravity-core/repos/packages/agent-os/src/agent_os/build_memory_library.py)
*   **Назначение:** Ранжирование и очистка знаний. Перевод воспоминаний о билдах и алгоритмах по цепочке статусов `candidate` → `validated` → `gold` на основе успешности повторного использования.

### 5️⃣ Контур 5: Библиотека Визуального Превосходства (Design Knowledge Engine)
*   **Source of Truth:** [design-system/](file:///Users/user/antigravity-core/repos/packages/design-system/)
*   **Назначение:** Генерация премиальных UI-интерфейсов из CSV-баз стилей/палитр и агрегация компонентов Stitch/21st/MagicUI.

### 6️⃣ Контур 6: Аналитика Выполнения (Trace-to-Metrics Loop)
*   **Source of Truth:** [trace_validator.py](file:///Users/user/antigravity-core/repos/packages/agent-os/src/agent_os/trace_validator.py)
*   **Назначение:** Анализ следов выполнения (`AGENT_OS_TRACE_FILE`), расчет пропускной способности моделей, стоимости выполнения задач в токенах, вычисление Flake Rate и автоматическое обновление Build Memory.

### 7️⃣ Контур 7: Эволюция и Безопасные Патчи (Zera Evolution Protocol)
*   **Source of Truth:** [zera_promotion_policy.yaml](file:///Users/user/antigravity-core/configs/tooling/zera_promotion_policy.yaml)
*   **Назначение:** Безопасное самообновление агента Zera. Включает обязательное shadow-тестирование (Rehearsal), контроль лимитов попыток самомодификации и автоматический откат при нарушении стабильности.
