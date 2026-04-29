# 🌌 Antigravity Zera Meta-Algorithm v1.0

> [!IMPORTANT]
> Это высшая операционная спецификация системы **Antigravity-Core v3.0**. 
> Алгоритм объединяет принципы детерминированного роевого управления, гибридной семантической памяти и эстетической безупречности.

---

## 1. Архитектурная Триада (The Triad)

Система базируется на трех фундаментальных столпах:

1.  **Детерминированный Рой (Deterministic Swarm)**: Каждая роль (`Architect`, `Engineer`, `Reviewer`) работает в строго изолированном контексте с жесткими лимитами конкуренции.
2.  **Гибридная Память (Hybrid Semantic Memory)**: Сочетание BM25 (поиск по тексту) и LightRAG (графовая семантика) через `LayeredMemoryRetriever`.
3.  **Дрейф-Контроль (Drift Integrity)**: Автоматическая валидация каждого изменения через `DriftValidatorNode` против `01_WORKSPACE_OPS.md`.

---

## 2. Операционный Цикл (The Cycle)

Любая задача (C1-C5) проходит через следующий пайплайн:

### I. Triage & Intake (C1-C5)
- Определение сложности и типа задачи.
- Выбор пути: **⚡ Fast** (C1-C2), **🔧 Quality** (C3), **🐝 Swarm** (C4-C5).
- Инициализация `LaneLock` для предотвращения коллизий.

### II. Context Synthesis
- Извлечение данных из `LayeredMemoryRetriever`:
  - `Session Layer` (актуальный контекст).
  - `Project Layer` (локальные правила).
  - `Semantic Layer` (**LightRAG Knowledge Graph**).
  - `Workspace Layer` (глобальные стандарты).

### III. Execution (Role-Isolated)
- **Architect Mode**: Формирование `implementation_plan.md` и ADR.
- **Engineer Mode**: Реализация в `/src` с соблюдением `TECH_STANDARDS`.
- **Drift Audit**: Автоматическая проверка на "замусоривание" корня, нарушение вложенности и корректность путей.

### IV. Consolidation & Review
- Прохождение `Quality Gates`.
- Слияние изменений через `Reviewer Gate`.
- Обновление `Build Memory` и `LightRAG Index`.

---

## 3. Матрица Эффективности (Kilo-Mode)

| Уровень (Tier) | Модель (Primary) | Режим (Mode) | Контроль Качества |
| :--- | :--- | :--- | :--- |
| **C1-C2** | Gemini 2.0 Flash (Free) | Direct | Lint + Basic Test |
| **C3** | Qwen 2.5 72B (Free) | Code/Debug | Reviewer Gate |
| **C4-C5** | Gemini 2.0 Pro / GLM-5 | Swarm/Architect | Multi-Agent Audit + Drift Guard |

---

## 4. Эстетические Константы (Design DNA)

- **UI**: Premium B2B, Dark Mode by default, Glassmorphism, AI-generated static assets for Hero sections.
- **Code**: Фрактальная структура, отсутствие "hacks", 100% покрытие DoD.

---

## 5. Эволюционный Роллбек (Self-Healing)

При обнаружении критического дрейфа (`risk_level: critical`) или провале тестов, система инициирует `apply_rollback`:
1.  **Lockdown**: Приостановка всех активных миссий в пораженном слое.
2.  **Revert**: Откат к последнему стабильному `Build Memory` состоянию.
3.  **Root Cause**: Автоматическая генерация ADR-ошибки для предотвращения повторения дрейфа.

---

**Version:** 1.0.0  
**Authored by:** ZeRa Meta-Orchestrator  
**Status:** Active Governance Doc
