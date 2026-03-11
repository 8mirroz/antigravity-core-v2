# MODEL_ROUTING_POLICY_RU (DEPRECATED / COMPAT)

Этот документ сохранен как совместимый исторический слой.
Актуальная маршрутизация в Antigravity v4 определяется **не здесь**.

## Статус
- `deprecated` для новой разработки и новых интеграций.
- `compat` только для legacy-компонентов (например, частей `agent-os` до полной миграции).

## Актуальный источник истины (v4)
- `configs/orchestrator/router.yaml` — матрица `T1-T7` / `C1-C5`, path, лимиты, роли.
- `configs/orchestrator/models.yaml` — алиасы `$AGENT_MODEL_*` -> конкретные модели.
- `configs/tooling/model_providers.json` — topology/budget/provider pools (операционный слой).

## Что осталось legacy
- `configs/tooling/model_routing.json` — **compat layer** для старых роутеров/скриптов.
- `.agent/config/model_router.yaml` — legacy free-first YAML (fallback/compat).

## Правило совместимости
Если `configs/tooling/model_routing.json` конфликтует с `configs/orchestrator/router.yaml`,
приоритет у `router.yaml` (v4).

## Примечание
Старые термины `free/light/quality/reasoning` могут использоваться как provider-tier слой,
но не должны заменять v4 orchestration routing (`Fast/Quality/Swarm Path`).
