# KI: Adaptation System — Система адаптации агента

**Версия:** 1.0 | **Дата:** 2026-04-07 | **Статус:** Active

---

## Что это

Система адаптации — набор протоколов, паттернов и метрик, которые делают каждую сессию
агента быстрее и надёжнее предыдущей. Работает на 5 уровнях:

1. **Readiness Scan** — оценка готовности перед стартом (R1–R5)
2. **Context Calibration** — загрузка минимально необходимого контекста
3. **Strategy Selection** — выбор стратегии выполнения
4. **Execution Monitor** — мониторинг дрейфа и бюджета в процессе
5. **Retro Capture** — сохранение паттернов для следующих сессий

---

## Ключевые файлы

| Файл | Назначение |
|------|-----------|
| `templates/adaptation/session-bootstrap.yaml` | Главный протокол сессии |
| `templates/adaptation/pattern-library.yaml` | 13 паттернов с hit_rate |
| `templates/adaptation/readiness-score.schema.json` | Схема оценки R1-R5 |
| `templates/adaptation/efficiency-dashboard.json` | Метрики эффективности |
| `templates/adaptation/workflows/context-calibration.md` | Workflow калибровки |
| `templates/adaptation/workflows/retro-capture.md` | Workflow захвата ретро |
| `templates/adaptation/workflows/self-improvement-loop.md` | Цикл самоулучшения |

---

## Readiness Tiers

```
R5 (90-100): Прямой старт. Паттерн найден, память свежая, контекст загружен.
R4 (75-89):  Быстрая проверка. Загрузить 1-2 KI файла.
R3 (55-74):  Калибровка. Загрузить релевантные KI, проверить паттерны.
R2 (35-54):  Запросить уточнения у пользователя перед стартом.
R1 (0-34):   Стоп. Диагностировать проблему (конфликт правил? устаревшая память?).
```

---

## Стратегии выполнения

| Стратегия | Когда | Экономия токенов |
|-----------|-------|-----------------|
| `direct_patch` | C1, blast_radius=low | ~60% |
| `pattern_apply` | known_pattern AND C1-C2 | ~40% |
| `plan_then_patch` | C3, reversibility=high | ~20% |
| `research_then_plan` | ambiguity > 0.7 | -10% (оправдано) |
| `critic_first` | C4+, blast_radius=critical | 0% |
| `swarm_debug` | C5, multiple hypotheses | -30% (только C5) |

---

## Паттерны (топ по hit_rate)

| ID | Паттерн | hit_rate | avg_tokens |
|----|---------|----------|-----------|
| P-FIX-002 | Missing Dependency Fix | 0.92 | 400 |
| P-FIX-003 | Env Variable Missing | 0.88 | 500 |
| P-ROUTE-001 | Task Complexity Classification | 0.85 | 300 |
| P-FIX-001 | TypeScript Type Error Fix | 0.81 | 800 |
| P-SCAFFOLD-001 | Next.js App Router Scaffold | 0.72 | 3500 |

---

## Метрики целей

```yaml
first_pass_success_rate: >= 0.80
pattern_match_rate:      >= 0.50
context_utilization:     >= 0.65
rollback_rate:           <= 0.05
avg_readiness_score:     >= 75
```

---

## Интеграция

- `configs/orchestrator/router.yaml` → блок `adaptation:`
- `configs/tooling/workflow_sets_catalog.json` → `adaptation_bootstrap`, `adaptation_self_improve`
- Режимы: `/adapt` (bootstrap), `/adapt-improve` (self-improvement loop)
- `always_run_preflight` включает `adaptation_bootstrap` автоматически

---

## Self-Improvement Loop

Запускается автоматически:
- Каждые 10 сессий
- При `first_pass_success_rate < 0.70`
- Вручную: `/adapt-improve`

Применяет изменения автоматически только при `risk=low`.
Изменения порогов требуют одобрения.
Максимум 3 изменения за цикл.
Shadow validation: 3 сессии перед промоутом.
