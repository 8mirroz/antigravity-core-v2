# Workflow: Retro Capture

**Trigger:** После каждой завершённой сессии (обязательно для C2+)
**Complexity:** C1 | **Time budget:** ≤60 сек

---

## Цель

Сохранить паттерн успеха/неудачи в память для будущих сессий.
Принцип: каждая сессия должна делать следующую быстрее.

---

## Шаг 1: Определить тип результата

```
success = task completed AND user satisfied AND no rollback
partial = task completed WITH workarounds or caveats
failure = task not completed OR rollback required
```

---

## Шаг 2: Собрать метрики сессии

```yaml
session_metrics:
  task_id: "<uuid>"
  task_type: "T1-T7"
  complexity: "C1-C5"
  strategy_used: "pattern_apply | plan_then_patch | ..."
  pattern_matched: "P-XXX-NNN | null"
  skill_chain_used: "feature_planning | api_design | bug_triage | safety_setup | domain_alignment | null"
  skill_chain_step: "<int> | null"   # на каком шаге цепочки завершили
  tokens_used: <int>
  duration_ms: <int>
  files_modified: <int>
  context_files_loaded: <int>
  context_utilization: <float>  # used/loaded
  result: "success | partial | failure"
  failure_mode: "<string> | null"
  rollback_required: <bool>
```

---

## Шаг 3: Записать в memory.jsonl

```json
{
  "timestamp": "<ISO8601>",
  "type": "session_retro",
  "task_type": "T3",
  "complexity": "C2",
  "strategy": "pattern_apply",
  "pattern": "P-SCAFFOLD-001",
  "skill_chain": null,
  "skill_chain_step": null,
  "tokens": 3200,
  "duration_ms": 45000,
  "result": "success",
  "reusable_insight": "Next.js scaffold with Tailwind: copy template, update package.json, run npm install",
  "tags": ["nextjs", "scaffold", "frontend"]
}
```

---

## Шаг 4: Обновить pattern hit_rate (если pattern был использован)

```
Если result == "success":
  pattern.uses += 1
  pattern.successes += 1
  pattern.hit_rate = successes / uses

Если result == "failure":
  pattern.uses += 1
  pattern.hit_rate = successes / uses
  Если hit_rate < 0.30 → пометить для review
```

---

## Шаг 5: Обновить efficiency-dashboard.json

Обновить rolling_7d метрики:
- `total_sessions += 1`
- `first_pass_success_rate` = recalculate
- `avg_tokens_by_tier[complexity]` = rolling average
- `pattern_match_rate` = recalculate

---

## Шаг 6: Триггер self-improvement (если нужно)

```
Если total_sessions % 10 == 0 → запланировать self-improvement-loop.md
Если first_pass_success_rate < 0.70 → немедленно запустить self-improvement-loop.md
```

---

## Быстрый путь (C1 задачи)

Для C1: только шаги 2 и 3. Пропустить 4-6.
Время: ≤15 сек.
