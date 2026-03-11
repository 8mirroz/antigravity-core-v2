---
description: "Запуск и анализ унифицированного бенчмарка мультиагентной системы"
---

# Run Benchmark Workflow

## Trigger
- Команда `/benchmark`
- После изменения `models.yaml`, `router.yaml`, или `model_providers.json`

## Инструкции для агента

### Шаг 1: Подготовка
1. Прочитай `configs/tooling/benchmark_suite.json`.
2. Создай изолированную директорию `~/lab/benchmark-run-<date>/`.
3. Для каждого test_case подготовь минимальный проект-заглушку.

### Шаг 2: Исполнение
1. Для каждого test_case:
   a. Запусти задачу через стандартный triage flow.
   b. Замерь: duration, tools_used, escalations, ralph_scores, pass/fail.
   c. Запиши `benchmark_run_completed` trace event.
2. НЕ прерывай бенчмарк при единичном фейле — продолжай остальные.

### Шаг 3: Анализ и отчет
1. Рассчитай composite score по формуле из `benchmark_suite.json`.
2. Сравни с предыдущим прогоном (если есть `docs/ki/benchmark_history.json`).
3. Сформируй отчет:
   - Таблица результатов по test_case.
   - CLEAR dimensions breakdown.
   - Рекомендации (какие модели/пути показали регрессию).
4. Сохрани: `docs/ki/benchmark_<date>.md` + обнови `benchmark_history.json`.
