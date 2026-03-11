# Antigravity Global Rules (Workspace specific)

> **Обратите внимание**: Это локальное дополнение к правилам. 
> Основные законы системы (L0 - GLOBAL GOVERNANCE) передаются агенту автоматически через системный промпт (user_global). 
> В данном файле описаны только специфичные для репозитория правила.

## 1. Project Selection & Quality Gate
Любая задача проходит через фильтр перед началом исполнения:
1. Понятен бизнес-кейс (persona & distribution)?
2. Time-to-MVP ≤ 7 дней?
3. Понятна монетизация?
4. Реюз компонентов ≥ 60%?
Если хоть один пункт `net` — задача перемещается в `lab/`.

## 2. CI/CD и Деплой (Опционально)
- В данный момент деплой производится вручную или через Vercel / Cloudflare интеграции.
- Ни один агент не имеет права без подтверждения пушить в production.

## 3. Репо-специфичные настройки
- Термины (v4.1):
  - **orchestration path**: `Fast Path / Quality Path / Swarm Path` из `configs/orchestrator/router.yaml`
  - **provider tier**: `free / quality / reasoning` из `model_providers.json` (операционный слой)
  - **compat layer**: legacy файлы, используемые только для миграции/валидации (`model_routing.json`, `.agent/config/model_router.yaml`)
- Любые изменения в системном ядре (оркестрация, routing) требуют ADR.
- Матрица маршрутизации (T1-T7, C1-C5) загружается через `mcp-antigravity-context` (`configs/orchestrator/router.yaml`).
- Пул моделей и их переменные окружения определяются файлом `configs/orchestrator/models.yaml` и `configs/tooling/model_providers.json`.
- **Fallback Matrix** (Резервный слой): В случае недоступности `mcp-antigravity-context`, агенту предписывается использовать следующую базовую матрицу:
  - T1-T2 (Trivial/Simple) -> `$AGENT_MODEL_FREE`
  - T3-T4 (Medium) -> `$AGENT_MODEL_CODER_PRIMARY`
  - T5-T7 (Complex/Critical) -> Остановка и запрос ручного вмешательства.
- Используйте workflow `ralph-loop` для поиска лучшего решения среди бесплатных моделей перед эскалацией на премиум.
