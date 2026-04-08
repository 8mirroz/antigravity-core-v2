# Workflow: Adaptation Self-Improvement Loop

**Trigger:** После каждых 10 завершённых сессий ИЛИ при `first_pass_success_rate < 0.70`
**Complexity:** C2 | **Path:** Fast Path | **Agent:** 1

---

## Цель

Автоматически улучшать систему адаптации на основе накопленных данных сессий.
Паттерн: OpenDevin self-reflection + AutoGPT improvement loop + CrewAI critic agent.

---

## Шаг 1: Сбор данных (≤5 мин)

```
Прочитать:
- templates/adaptation/efficiency-dashboard.json
- .agent/memory/memory.jsonl (последние 20 записей)
- logs/agent_traces.jsonl (последние 50 трейсов)
```

Вычислить за период:
- `first_pass_success_rate` = успешных / всего
- `pattern_match_rate` = pattern_apply / всего
- `avg_tokens_by_tier` = среднее по C1-C5
- `false_swarm_rate` = swarm на C1-C3 / всего swarm
- `top_failure_modes` = топ-3 причины неудач

---

## Шаг 2: Диагностика

Для каждой метрики ниже цели:

| Метрика | Цель | Если ниже → |
|---------|------|-------------|
| `first_pass_success_rate` | ≥0.80 | Найти топ failure mode, добавить правило в pattern-library |
| `pattern_match_rate` | ≥0.50 | Добавить новые паттерны из успешных сессий |
| `context_utilization` | ≥0.65 | Ужесточить context_budget в session-bootstrap.yaml |
| `false_swarm_rate` | ≤0.05 | Снизить порог swarm_guard |
| `avg_tokens C1` | ≤2000 | Найти раздутые контексты, добавить pruning rule |
| `skill_chain_adoption` | ≥0.30 | Если T4/C3+ задачи не используют chain → добавить trigger в signals |
| `skill_chain_completion` | ≥0.70 | Если chain начат но не завершён → найти шаг с наибольшим drop-off |

---

## Шаг 3: Генерация улучшений

Для каждой найденной проблемы создать `candidate_update`:

```yaml
id: "IMP-<timestamp>-<seq>"
target_file: "templates/adaptation/<file>"
change_type: "add_pattern | update_threshold | add_rule | update_budget"
proposal: "<конкретное изменение>"
expected_gain: "<метрика> +<delta>"
evidence: "<N сессий, success_rate delta>"
risk: "low | medium | high"
requires_approval: <true если risk=high>
```

---

## Шаг 4: Применение (bounded)

**Автоматически применять** (risk=low):
- Добавление новых паттернов в `pattern-library.yaml`
- Обновление `hit_rate` существующих паттернов
- Обновление метрик в `efficiency-dashboard.json`

**Требуют одобрения** (risk=medium/high):
- Изменение порогов в `session-bootstrap.yaml`
- Изменение `context_budget` по тирам
- Изменение `swarm_guard` правил

---

## Шаг 5: Валидация

После применения изменений:
1. Запустить следующие 3 сессии в shadow mode (старые + новые правила параллельно)
2. Если `success_rate_delta >= 0` → промоутить изменение
3. Если `success_rate_delta < -0.05` → откатить, добавить в `failed_improvements`

---

## Шаг 6: Retro capture

Записать в `.agent/memory/memory.jsonl`:
```json
{
  "type": "self_improvement",
  "improvements_applied": N,
  "improvements_pending": N,
  "metrics_before": {},
  "metrics_after": {},
  "next_review_trigger": "10_sessions_or_success_rate_below_0.70"
}
```

---

## Guardrails

- НИКОГДА не изменять `configs/rules/` без явного одобрения
- НИКОГДА не ослаблять `never_autonomous` правила из `autonomy_policy.yaml`
- НИКОГДА не изменять `budget_policy.yaml` hard limits
- Максимум 3 изменения за один цикл
- Dry-run обязателен для всех изменений порогов
