# ROUTING_CONSUMERS_INVENTORY_2026-02-23

Дата: 2026-02-23
Статус: Wave 0 inventory (runtime + policy drift map)

## Цель
Зафиксировать все потребители routing-логики и разделить их на:
- `runtime primary`
- `compat runtime`
- `validator / diagnostics`
- `docs / historical references`

## Канонический v4 контур (Primary)

### 1. Orchestrator routing + aliases
- `configs/orchestrator/router.yaml` — task/complexity -> path/resources + exceptions (`ui_fast_path`)
- `configs/orchestrator/models.yaml` — `$AGENT_MODEL_*` alias map

### 2. Runtime router (agent-os)
- `repos/packages/agent-os/src/agent_os/model_router.py`
  - Загружает v4 `router.yaml` и `models.yaml` как primary
  - Legacy JSON/YAML использует как compat fallback

### 3. Context-on-demand (rules retrieval)
- `repos/packages/mcp_context/src/readContext.ts`
  - topic `routing` -> `configs/orchestrator/router.yaml` + `models.yaml`
- `repos/packages/mcp_context/src/index.ts`
  - tool: `get_antigravity_context`

### 4. CLI entrypoints (v4-aware)
- `repos/packages/agent-os/scripts/swarmctl.py`
  - `triage`, `route`, `run`, `bootstrap.routing_hints` используют `resolve_route_context()` -> `ModelRouter`
  - route outputs содержат `routing_source`, `orchestration_path`

## Compat runtime (временный слой, под удаление волнами)

### 1. Legacy routing matrix JSON
- `configs/tooling/model_routing.json`
  - используется как compat input в `ModelRouter`
  - используется в тестах для cross-check (`test_model_router.py`)
  - не должен быть primary source для новых runtime decisions

### 2. Legacy free-first YAML
- `.agent/config/model_router.yaml`
  - legacy mode (`ROUTER_MODE=legacy`) в `agent-os`
  - compat validation в `swarmctl doctor` и `routing_consistency_checker.py`

## Validators / Diagnostics (должны видеть и v4, и compat)
- `repos/packages/agent-os/scripts/routing_consistency_checker.py`
  - проверяет v4 `router.yaml` / `models.yaml`
  - проверяет compat drift (`model_routing.json`, `.agent/config/model_router.yaml`)
- `repos/packages/agent-os/scripts/swarmctl.py doctor`
  - mandatory: v4 configs
  - optional warning: legacy compat files
- `repos/packages/agent-os/scripts/workflow_model_alias_validator.py`
  - active workflows/skills -> unknown aliases + hardcoded model IDs

## Docs / Historical references (не runtime source-of-truth)

### Active human-readable policy (aligned / compat-noted)
- `configs/rules/GLOBAL_RULE_RU.md` — указывает v4 routing/model sources
- `docs/ki/MODEL_ROUTING_POLICY_RU.md` — помечен `DEPRECATED / COMPAT`
- `docs/ki/MCP_PROFILE_POLICY_RU.md` — `COMPAT / ACTIVE FOR MCP PROFILES`

### Legacy references (historical only, требует маркировки/архивации)
- `docs/ki/AGENT_OS_V2_RU.md`
- `docs/ki/QWEN_EFFICIENCY_CARD.md`
- `docs/ki/QWEN_NEO_INTEGRATION_EFFICIENCY_2026-02-22.md`
- `docs/ki/ANTIGRAVITY_V3_1_SYNC_CAPTURE_2026-02-22.md`
- `configs/rules/QWEN.md` (ссылки на legacy router в контексте v3.1)

## Точки дрейфа (по состоянию на инвентаризацию)
1. `model_providers.json` (`hybrid`) vs `.agent/config/model_router.yaml` (`free-first`) — precedence warning
2. Legacy docs still mention `model_routing.json` as source-of-truth (historical context)
3. `README`/старые KI отчеты содержат legacy routing references и должны быть явно помечены как historical/compat

## Рекомендованный порядок cleanup (routing domain)
1. Keep v4 primary (already done in runtime router + swarmctl)
2. Continue compat validation during migration
3. Move legacy runtime references to diagnostics-only
4. Archive or stub legacy routing docs after wave acceptance
