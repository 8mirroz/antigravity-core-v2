---
description: Протокол лечения ошибок (Error Healing Protocol) с использованием Perplexity
---

# Error Healing Workflow (Agent OS v2)

**Trigger**: CI/CD Failure, Pre-commit hook failure, or Runtime Exception.
**Role**: Fast Path (C1–C2) или Swarm (C4–C5) в зависимости от triage.

## 1. Detection (Triage)
- **Input**: Error Log, Stack Trace.
- **Action**:
  1) Классифицируй задачу через `.agent/workflows/triage.md` (обычно T2).
  2) Выбери путь:
     - C1–C2 → Fast Path: минимальный план → фикс → точечная проверка.
     - C3 → quality tier: фикс + обязательная проверка.
     - C4–C5 → Swarm: план (swarm-plan) → исполнение → review (swarm-review).
  3) Если проблема связана с React/Next.js (включая производительность, hooks, re-renders), ОБЯЗАТЕЛЬНО активируй и используй навык `react-doctor-analyzer`.

## 2. Research Phase (Perplexity)
Использовать **только если нужно**:
- ошибка неочевидная / внешняя библиотека / несовместимость версий.

Результат ресерча должен быть коротким: 3–5 пунктов с конкретными действиями.

## 3. Analysis & Patching (The Cure)
**Action**:
- Найди root cause, а не “приклей пластырь”.
- Минимизируй diff (только то, что нужно).
- **Constraint**: фикс не ломает публичные интерфейсы без явного согласования.

## 4. Verification (The Test)
- **Action**: Apply the patch to a temporary branch/file.
- **Test**: Run the *exact* command that failed previously.
- **Loop**:
  - If Success -> Done.
  - If Fail -> Retry Step 2 with new error info (Max Retries: 3).

## 4.1 Escalation Tree

При исчерпании максимума ретраев (3) в шаге 4, определи тип проблемы и эскалируй:

| Тип проблемы | Эскалация | Контекст для передачи |
|:---|:---|:---|
| **External dependency** (версия, API, пакет) | → Swarm Path (C4) | Dependency name, version, error, attempted fixes |
| **Architecture / system design** | → Architect Agent | Full error trace, affected components, context dump |
| **Missing information** (неясные требования) | → Ask User | Конкретные вопросы, что именно неясно, варианты |
| **Default** (всё остальное) | → Quality Path (C3) | Full error trace, all 3 retry logs, hypothesis |

**Правила:**
- Никогда не зацикливайся после 3 неудачных попыток — всегда эскалируй.
- При эскалации передай: `task_summary`, `error_trace`, `attempted_fixes[]`, `hypothesis`.

## 5. Knowledge Capture (Immunity)
- **Action**: записать “ошибка → причина → фикс → проверка” в `docs/ki/` (коротко).
- **Promotion**: если проблема из-за практики — обновить `configs/rules/ENGINEERING_STANDARDS.md`.
