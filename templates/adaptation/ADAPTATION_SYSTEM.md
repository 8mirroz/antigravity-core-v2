# Antigravity Adaptation System v1.0

Система адаптации агента — динамическая калибровка готовности, контекста и стратегии
перед каждой сессией. Основана на паттернах SWE-agent, OpenDevin, CrewAI и AutoGPT.

## Архитектура

```
Session Start
    │
    ▼
[1] READINESS SCAN          ← проверка workspace, памяти, инструментов
    │
    ▼
[2] CONTEXT CALIBRATION     ← определение сложности, рисков, паттернов
    │
    ▼
[3] STRATEGY SELECTION      ← выбор пути (Fast/Quality/Swarm)
    │
    ▼
[4] EXECUTION               ← работа с мониторингом эффективности
    │
    ▼
[5] RETRO CAPTURE           ← сохранение паттернов в память
```

## Уровни готовности (Readiness Tiers)

| Tier | Score | Состояние | Действие |
|------|-------|-----------|----------|
| R5   | 90-100 | Fully Prepared | Прямой старт |
| R4   | 75-89  | Ready | Быстрая проверка контекста |
| R3   | 55-74  | Needs Calibration | Загрузить релевантные KI |
| R2   | 35-54  | Degraded | Запросить уточнения у пользователя |
| R1   | 0-34   | Not Ready | Остановиться, диагностировать |

## Сигналы готовности

### Положительные (+)
- `memory_hit_rate > 0.6` → +15 pts
- `known_pattern_match == true` → +20 pts
- `workspace_structure_valid == true` → +10 pts
- `relevant_ki_loaded == true` → +15 pts
- `recent_similar_task_success == true` → +20 pts

### Отрицательные (-)
- `ambiguity_score > 0.7` → -20 pts
- `blast_radius == high` → -15 pts
- `external_dependency_unknown == true` → -10 pts
- `conflicting_rules_detected == true` → -25 pts
- `memory_stale > 7 days` → -10 pts

## Протокол сессии

### Фаза 1: Bootstrap (≤30 сек)
```
1. Прочитать configs/rules/WORKSPACE_STANDARD.md
2. Проверить .agent/memory/goal-stack.json
3. Загрузить релевантные KI из docs/ki/
4. Вычислить readiness_score
5. Выбрать стратегию
```

### Фаза 2: Execution Monitor
- Каждые 5 tool-calls: проверить drift от цели
- При unused_context_ratio > 0.4: сбросить лишний контекст
- При ошибке: применить systematic-debugging skill

### Фаза 3: Retro (≤60 сек)
```
1. Записать паттерн в .agent/memory/memory.jsonl
2. Обновить benchmark если применимо
3. Обновить goal-stack.json
```

## Метрики эффективности

```yaml
target_metrics:
  first_pass_success_rate: ">= 0.80"
  avg_tokens_per_task:
    C1: "<= 2000"
    C2: "<= 5000"
    C3: "<= 12000"
    C4: "<= 25000"
  context_utilization: ">= 0.65"
  pattern_match_rate: ">= 0.50"
  rollback_rate: "<= 0.05"
```

## Адаптивные правила

### Правило 1: Pattern-First
Если `known_pattern_match == true` → применить паттерн без deep reasoning.
Экономия: ~40% токенов.

### Правило 2: Context Pruning
Если `unused_context_ratio > 0.30` → выгрузить нерелевантные файлы.
Экономия: ~25% токенов.

### Правило 3: Swarm Guard
Если `complexity <= C3 AND single_agent_viable == true` → запретить swarm.
Экономия: ~60% времени.

### Правило 4: Memory-Backed Iteration
Перед любым scaffold → проверить build-memory на аналогичные проекты.
Экономия: ~50% setup-времени.

### Правило 5: Verification Budget
Выделить 15% токенов на верификацию. Не пропускать.

### Правило 6: Skill Chain Selection
Перед T4/C3+ задачей проверить `skill_chain_signals` из `session-bootstrap.yaml`.
Если сигнал совпадает — запустить цепочку, не отдельные скиллы.

| Сценарий | Skill Chain |
|---------|-------------|
| Новая фича / продукт | `feature_planning`: ubiquitous-language → write-a-prd → grill-me → prd-to-plan → writing-plans → executing-plans |
| Новый API / модуль | `api_design`: design-an-interface → grill-me → writing-plans → executing-plans |
| Баг / исследование | `bug_triage`: triage-issue → test-driven-development → verification-before-completion |
| Git безопасность | `safety_setup`: git-guardrails → finishing-a-development-branch |
| Терминология неясна | `domain_alignment`: ubiquitous-language → grill-me |

## Интеграция с router.yaml

```yaml
# Добавить в router.yaml:
adaptation:
  enabled: true
  readiness_check: true
  min_readiness_tier: "R3"
  auto_context_prune: true
  pattern_cache_path: ".agent/memory/patterns/"
  session_bootstrap_template: "templates/adaptation/session-bootstrap.yaml"
```
