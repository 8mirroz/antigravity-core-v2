# Pattern: Tool Usage Refinement (RSI-91)

> [!NOTE]
> Этот паттерн был извлечен из цикла самоэволюции RSI с оценкой **91/100**.

## Описание
Снижение частоты отказов при использовании инструментов через цепочки падений (fallback) и строгую валидацию путей.

## Технический стандарт
1. **Path-First Integrity:**
   - Всегда использовать абсолютные пути.
   - Проверять существование директории перед вызовом .
2. **Sequential over Parallel:**
   - Для критических операций (изменение конфигов) использовать последовательные вызовы  вместо параллельных.
   - Ожидание завершения (WaitMsBeforeAsync) должно быть не менее 500мс для синхронизации файловой системы.
3. **Error Recovery Chains:**
   - В случае ошибки  — переходить к AGENTS.md
CHANGELOG.md
Makefile
QWEN.md
README.md
RULES.md
VERSION
ag-auto
configs
docs
logs
outputs
pyrightconfig.json
repos
sandbox
scripts
templates
tmp
vault +  (через ).
   - В случае ошибки записи — проверять наличие блокировок (locks).

## Верификация
- Анализ  на предмет снижения .