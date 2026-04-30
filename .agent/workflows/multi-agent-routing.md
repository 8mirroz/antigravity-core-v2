---
description: Оптимальный алгоритм маршрутизации мультиагентской разработки (Adaptive Swarm)
---

# Multi-Agent Routing Workflow (Agent OS v3.1)

**Goal**: Максимальная скорость и качество при минимальных затратах через адаптивную маршрутизацию задач по профильным AI-моделям.

## 1. Model Inventory & Roles

| Роль / Модель | Платформа | Cost | Назначение |
|:---|:---|:---|:---|
| **Architect** (DeepSeek R1 FREE) | OpenRouter | FREE | Сложные Architectural Decision Records (ADR), проектирование контрактов API. |
| **Engineer** (DeepSeek V3 FREE) | OpenRouter | FREE | Написание сложного серверного кода, CLI, логика. |
| **Design Lead** (Gemini Flash FREE) | OpenRouter | FREE | Написание UI компонентов, стилизация. |
| **Reviewer / Security Audit** (Mistral Small FREE) | OpenRouter | FREE | Быстрые ревью кода, проверки безопасности и архитектуры. |
| **Routine Worker** (Gemini Flash FREE) | OpenRouter | FREE | Конфиги, бойлерплейт, миграции, рутинные обновления. |

## 2. Routing Matrix: Автоматический выбор пути

При поступлении задачи Orchestrator (Gemini 3.1) классифицирует её сложность (C1-C5) согласно `TASK_ROUTING.md` и направляет по одному из трех путей:

### Path 1: ⚡ Fast Path (C1 - C2)
**Цель**: Решить задачу бесплатно и быстро.
1. Запуск **Gemini Flash FREE / Qwen 2.5 FREE**.
2. Агент выполняет задачу.
3. Обязательный **Self-verify**: тот же агент запускает тесты/линтеры.
4. Если успех ➔ финиш. Ralph's Loop отключен.

### Path 2: 🔧 Quality Path (C3)
**Цель**: Баланс скорости и качества для средних задач.
1. Engineer (DeepSeek V3 FREE) пишет код. Обязательный запуск **Ralph's Loop** с минимальным числом итераций = 3.
2. Reviewer (Mistral Small FREE) проводит финальный Quality Gate.
3. Если ревью провалено ➔ Agent исправляет (макс. 2 попытки).
4. Если успех ➔ запись в базу знаний (KI).

### Path 3: 🐝 Swarm Path (C4 - C5)
**Цель**: Решение кросс-доменных, сложных задач с максимальной безопасностью.
1. **Plan**: **DeepSeek R1 FREE** (Architect) создает строгий `implementation_plan.md` (1 шаг = 1 файл).
2. **Execute (Parallel Sprint)**:
   - **DeepSeek V3 FREE** пишет сложную логику. Обязательный запуск **Ralph's Loop**.
   - **Gemini Flash FREE** генерирует UI/шаблоны.
   
   **2.5. Dynamic Handoff (опционально)**: Если агент-исполнитель обнаруживает, что подзадача выходит за рамки его специализации:
   - Формируется `handoff_contract` (`configs/tooling/handoff_contract.json`).
   - Задача передается агенту целевого lane напрямую.
   - Записывается `handoff_executed` trace event (максимум 2 handoff'а, иначе возврат к Orchestrator).

   **Handoff Safeguards:**
   1. **Max chain depth: 2** — A→B→C допустимо, A→B→C→D запрещено. При превышении — возврат к Orchestrator.
   2. **No circular handoffs** — A→B→A запрещено. Каждый handoff записывает `visited_agents[]`; если target уже в списке — reject + escalate к Orchestrator.
   3. **Required handoff payload** — каждый handoff обязан включать: `task_summary`, `completed_work`, `remaining_work`, `context_files`.
   4. **Timeout: 10 min per agent step** — если агент не завершил за 10 минут, handoff прерывается, задача эскалируется к пользователю с контекстом.
   5. **Dead-letter** — если target agent недоступен (ошибка, перегрузка), задача логируется в trace как `handoff_dead_letter` + уведомление пользователю.

3. **Deep Review**: **Mistral Small FREE** проводит проверку безопасности и регрессии.
4. Если успех ➔ обновление Knowledge Items (`docs/ki/`) и паттернов (`docs/patterns/`).

## 3. Escalation Rules (Правила эскалации)

Система должна уметь признавать поражение модели:
- **Fast Path (FREE)** ➔ Если агент терпит неудачу (ошибка тестов/линтера) **2 раза**, задача снимается с него и передается в **Quality Path (C3)**.
- **Quality Path** ➔ Если Quality Gate не пропускает код после **2 итераций исправлений**, задача масштабируется до **Swarm Path (C4)**.
- **Ralph's Loop** ➔ Если за 7 итераций ни одно решение не достигает `min_acceptable_score`, переключение на Premium модели.

## 4. Ralph's Loop Integration (Infinite Improvement)

Каждая задача C3-C5 обязана пройти через цикл самоулучшения:
- Активация: `ralph_loop: {enabled: true}`
- Цикл: Выполнение N независимых попыток решения задачи разными моделями из пула.
- Оценка: Каждая попытка оценивается (correctness, speed, token_efficiency).
- Принятие: Выбор лучшего решения из всех сгенерированных.

## 5. Self-Learning Loop (Самообучение системы)

Для аккумуляции опыта:
1. **Retro Logging**: После С3+ задачи Workflow `self-learning-retro` формирует метрики.
2. **KI Generation**: Отчет сохраняется в `docs/ki/`.
3. **Pattern Extraction**: Специфичные паттерны сохраняются в `docs/patterns/`.

## 6. Execution Monitor

- Всегда начинать задачу с `.agent/workflows/triage.md`.
