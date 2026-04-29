# System Interaction Architecture v4.1

Дата: 2026-02-23
Статус: Canonical architecture overview (v4.1 cleanup baseline)

## 1. Цель документа
Описать единую схему взаимодействия слоев системы Antigravity:
- rules / governance
- routing / model aliasing / provider budgets
- workflows / skills
- memory
- execution / telemetry / validators

Документ предназначен для инженеров и агентов, которые меняют системные правила/алгоритмы.

## 2. Принципиальная схема (верхний уровень)

```text
User / Operator intent
  -> Task classification (T1..T7, C1..C5)
  -> Orchestrator routing (configs/orchestrator/router.yaml)
  -> Model alias resolution (configs/orchestrator/models.yaml)
  -> Provider/budget selection (configs/tooling/model_providers.json)
  -> MCP profile selection (configs/tooling/mcp_profiles.json)
  -> Context loading (mcp-antigravity-context + targeted docs)
  -> Workflow + Skills execution (.agent/workflows + .agent/skills)
  -> Verification (doctor/checkers/tests)
  -> Memory capture (runtime memory + build library + repo catalog)
```

## 3. Слои и ответственность

### 3.1 Governance / Human rules layer
- Файлы: `configs/rules/*.md`, `~/.gemini/GEMINI.md`
- Назначение: policy, ограничения, стиль исполнения, безопасность, термины
- Важно: human-readable слой не должен быть runtime source-of-truth для маршрутизации

### 3.2 Routing / Orchestration layer (runtime source-of-truth)
- `configs/orchestrator/router.yaml`
  - T/C матрица
  - path (`Fast`, `Quality`, `Swarm`)
  - ресурсы (agents/tools/audit)
  - machine-readable exceptions (`routing.exceptions.*`, например `ui_fast_path`)
- `configs/orchestrator/models.yaml`
  - alias map `$AGENT_MODEL_*` -> конкретные модели
- `configs/tooling/model_providers.json`
  - provider topology, budgets, provider-tier candidate pools

### 3.3 Runtime router implementation (agent-os)
- `repos/packages/agent-os/src/agent_os/model_router.py`
- Обязанности:
  - v4 routing as primary
  - alias resolution via `models.yaml`
  - provider-tier selection via `model_providers.json`
  - compat fallback (legacy JSON/YAML) в migration period
  - telemetry (`routing_source`, `orchestration_path`, v4 metadata)

### 3.4 Workflow + Skills orchestration layer
- Workflow sets: `.agent/config/workflow_sets.active.json`
- Workflows: `.agent/workflows/*.md`
- Skills source: `configs/skills/*`
- Skills runtime copy: `.agent/skills/*`
- Принцип:
  - workflow logic uses aliases (`$AGENT_MODEL_*`)
  - skills avoid hardcoded provider/model strings
  - workflow/skill prompts do not duplicate large rule files when MCP context topic is sufficient

### 3.5 Context loading layer
- MCP server: `repos/packages/mcp_context` (`mcp-antigravity-context`)
- Tool: `get_antigravity_context`
- Topics (current): `routing`, `standards`, `security`, `meta_prompt`
- Принцип:
  - topic-based loading instead of bulk loading rules
  - local file read fallback only if MCP unavailable

### 3.6 Memory layer (layered, file-based)
- Runtime memory: `.agent/memory/memory.jsonl`
- Build memory library: `.agent/memory/build-library/`
- Repo catalog memory: `.agent/memory/repos-catalog/`
- Query adapter / validator / compaction tools:
  - `repos/packages/agent-os/scripts/memory_query_adapter.py`

### 3.7 Validation & diagnostics layer
- `swarmctl doctor`
- `routing_consistency_checker.py`
- `mcp_profile_consistency_checker.py`
- `skill_drift_validator.py`
- `workflow_model_alias_validator.py`
- Unit tests + smoke checks

## 4. Канонический runtime flow (детально)
1. `swarmctl triage/route/run/bootstrap` классифицирует задачу (`T`, `C`).
2. `resolve_route_context()` вызывает `ModelRouter` и возвращает:
   - `model_tier`
   - `routing_source`
   - `orchestration_path`
   - `mcp_profile`
   - telemetry
3. Выбирается workflow set / execution path.
4. Workflow steps получают ограниченный контекст (MCP topics + repo evidence).
5. Исполнение и verification.
6. Память обновляется:
   - runtime memory (`MemoryStore`)
   - build memory / repo catalog (по workflow или maintenance task)
7. Validators / doctor обеспечивают консистентность и обнаружение drift.

## 5. Совместимость (compat) и hard cleanup policy
- Compat слой допустим только временно:
  - `configs/tooling/model_routing.json`
  - `.agent/config/model_router.yaml`
- Их роль:
  - compat mode
  - drift validation
  - migration diagnostics
- Они не должны быть primary routing source в runtime consumers.

## 6. Контракты CLI (v4.1 baseline)
### `swarmctl triage`
Обязательные поля:
- `task_type`
- `complexity`
- `model_tier`
- `mcp_profile`
- `routing_source`
- `orchestration_path`

### `swarmctl route`
Обязательные поля:
- всё из `triage`
- `primary_model`
- `fallback_chain`
- budgets (`max_input_tokens`, `max_output_tokens`)
- `telemetry`

### `swarmctl bootstrap`
- `routing_hints` включает v4 route metadata
- optional `memory_recommendations` (при `AGENT_OS_MEMORY_RECOMMENDATIONS=1`)

### `swarmctl run`
- `route` payload включает route metadata + `mcp_profile`
- optional `memory_recommendations` (при `AGENT_OS_MEMORY_RECOMMENDATIONS=1`)

## 7. Что считать регрессией архитектуры
Регрессия, если:
- runtime consumer снова принимает routing решение через legacy file напрямую
- workflow/skill возвращаются к hardcoded model IDs
- docs объявляют compat файл source-of-truth
- doctor/checker перестают ловить unknown aliases / v4 missing configs
- route outputs теряют `routing_source` / `orchestration_path`

## 8. Минимальный acceptance pack для системных изменений
1. `python3 -m unittest repos/packages/agent-os/tests/test_model_router.py`
2. `python3 repos/packages/agent-os/scripts/routing_consistency_checker.py --json`
3. `python3 repos/packages/agent-os/scripts/workflow_model_alias_validator.py --json`
4. `python3 repos/packages/agent-os/scripts/skill_drift_validator.py --json`
5. `python3 repos/packages/agent-os/scripts/swarmctl.py triage "..."`
6. `python3 repos/packages/agent-os/scripts/swarmctl.py route "..."`
7. (Опционально) `python3 repos/packages/agent-os/scripts/memory_query_adapter.py --json freshness-check`

## 9. Rollout guidance (wave cutover)
- Делайте изменения волнами (domain-based), не big-bang.
- На каждую волну:
  - inventory
  - validators
  - cutover
  - docs update
  - acceptance pack
  - KI note
