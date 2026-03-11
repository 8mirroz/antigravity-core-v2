---
description: "Автоматическая промоция лучших решений из Ralph's Loop и ретроспектив в build-memory и docs/patterns"
---

# Auto-Evo Memory Promotion Workflow

## Trigger
- Задача C3+ завершена успешно (verification_result: pass).
- Ralph's Loop `best_score >= 0.85` (высокое качество).
- ИЛИ ретроспектива содержит паттерн с пометкой `reusable: true`.

## Инструкции для агента

### Шаг 1: Извлечение кандидата
1. Прочитай trace events текущего `run_id`.
2. Найди `ralph_best_selected` event.
3. Если `weighted_total >= 0.85`, извлеки:
   - Файлы, затронутые лучшей итерацией.
   - Ключевые решения (архитектурные паттерны, алгоритмы).
   - Конфигурации и зависимости.

### Шаг 2: Формирование записи
1. Создай `candidate` запись для Build Memory Library:
   - `slug`: краткое имя паттерна.
   - `category`: `architecture|component|algorithm|config|workflow`.
   - `evidence`: ссылки на trace events, файлы, тесты.
   - `quality_tier`: `candidate` (до ручной валидации).
2. Запиши `auto_evo_promotion` trace event.

### Шаг 3: Условная промоция
- В `docs/patterns/` создай файл по шаблону `PATTERN_TEMPLATE.md`.
- В `build-memory` добавь запись со статусом `candidate`.
- НЕ промотируй в `validated`/`gold` без человеческого ревью.
- Для промоции создай diff-spec и уведоми пользователя.

## Guard Rails
- Не промотируй решения из задач, завершившихся с эскалацией.
- Не промотируй, если в задаче были `policy_violation_detected` events.
- Максимум 5 auto-evo промоций в день (защита от спама).
