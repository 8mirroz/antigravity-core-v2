# RULES_SOURCE_OF_TRUTH_MATRIX_2026-02-23

Дата: 2026-02-23
Статус: Wave 0 inventory

## Цель
Зафиксировать единый приоритет источников правил/маршрутизации и снять двусмысленность между YAML/JSON/Markdown.

## Матрица источников истины

| Domain | Primary (machine-readable/runtime) | Secondary / Operational | Human-readable | Compat / Deprecated |
|---|---|---|---|---|
| Task + Complexity routing | `configs/orchestrator/router.yaml` | `mcp-antigravity-context` topic `routing` | `configs/rules/TASK_ROUTING.md` | `configs/tooling/model_routing.json` |
| Model aliasing | `configs/orchestrator/models.yaml` | env vars (`$AGENT_MODEL_*`) | `docs/patterns/PATTERN_MODEL_ALIASING_V4_2026-02-24.md` | hardcoded names in old workflows/docs |
| Provider topology + budgets | `configs/tooling/model_providers.json` | `ModelRouter` runtime logic | `docs/ki/OPENROUTER_REPORT_RU.md` (context only) | legacy assumptions in v3.x docs |
| MCP profile routing | `configs/tooling/mcp_profiles.json` | `swarmctl` / mcp profile checker | `docs/ki/MCP_PROFILE_POLICY_RU.md` | ad-hoc per-workflow MCP lists |
| Engineering standards | `mcp-antigravity-context` topic `standards` (served from `configs/rules/ENGINEERING_STANDARDS.md`) | local file read fallback | `configs/rules/ENGINEERING_STANDARDS.md` | duplicated guidance in prompts |
| Security rules | `mcp-antigravity-context` topic `security` (served from `configs/rules/SECURITY_RULES.md`) | local file read fallback | `configs/rules/SECURITY_RULES.md` | duplicated guidance in prompts |
| Meta prompt / core runtime context | `mcp-antigravity-context` topic `meta_prompt` | local file read fallback | `configs/rules/META_PROMPT.md` | prompt copies in legacy docs |
| Workspace governance | system prompt + `configs/rules/GLOBAL_RULE_RU.md` | `~/.gemini/GEMINI.md` runtime profile | `configs/rules/GLOBAL_RULE_RU.md` | old KI/policies without deprecation notes |

## Приоритет разрешения конфликтов
1. Runtime/machine-readable config (`configs/orchestrator/*`, `configs/tooling/*.json`)
2. MCP-served context snapshots (`get_antigravity_context`)
3. Human-readable rules/docs (`configs/rules/*.md`, `docs/ki/*.md`, `docs/patterns/*.md`)
4. Compat/legacy files (read-only for migration and validation)

## Практические правила для агентов и операторов
- Если `router.yaml` конфликтует с `TASK_ROUTING.md` -> выигрывает `router.yaml`.
- Если alias в workflow не существует в `models.yaml` -> workflow/skill должен быть исправлен, а не `ModelRouter`.
- `model_routing.json` и `.agent/config/model_router.yaml` используются только для compat mode / drift validation.
- Документы без deprecation-метки не должны ссылаться на legacy routing как source-of-truth.

## Текущий статус (2026-02-23)
- v4 routing + aliasing внедрены в `agent-os` runtime router и `swarmctl`
- `routing_consistency_checker.py` валидирует v4 и compat drift
- legacy policy docs `MODEL_ROUTING_POLICY_RU` / `MCP_PROFILE_POLICY_RU` уже размечены как compat/deprecated
