# System Change Release Checklist (Antigravity v4.1)

Назначение: lightweight release checklist для изменений в `rules -> routing -> workflows -> skills -> memory -> execution`.

## 1. Scope & Risk
- [ ] Изменение относится к одному домену/волне (routing, workflows/skills, memory, docs/governance) или явно описан multi-domain scope.
- [ ] Указан уровень риска (low / medium / high).
- [ ] Описан rollback target (какой checkpoint/коммит/файл возвращаем).
- [ ] Указано, какие compat слои затрагиваются.

## 2. Source-of-Truth Discipline
- [ ] Изменения в runtime routing внесены в `configs/orchestrator/router.yaml` (а не только в markdown docs).
- [ ] Новые model aliases добавлены в `configs/orchestrator/models.yaml`.
- [ ] Provider/budget changes отражены в `configs/tooling/model_providers.json`.
- [ ] MCP profile changes отражены в `configs/tooling/mcp_profiles.json`.
- [ ] Docs обновлены и не противоречат machine-readable конфигам.

## 3. Contracts / Schemas / CLI Output
- [ ] Зафиксированы изменения публичных контрактов (dataclasses/JSON outputs/schemas).
- [ ] Сохранена совместимость или описан compat период.
- [ ] Добавлены/обновлены telemetry fields (если меняется routing behavior).
- [ ] Обновлены consumers, зависящие от измененного контракта.

## 4. Workflows / Skills Hygiene
- [ ] В активных workflows/skills нет hardcoded provider/model strings (если не examples/archive).
- [ ] Все `$AGENT_MODEL_*` aliases существуют в `configs/orchestrator/models.yaml`.
- [ ] При изменении `configs/skills/*` / `ACTIVE_SKILLS.md` выполнен `swarmctl publish-skills`.
- [ ] `.agent/skills/.active_set_manifest.json` синхронизирован.

## 5. Memory Impact
- [ ] Понятно, влияет ли изменение на runtime memory / build-library / repos-catalog.
- [ ] При изменении memory форматов/индексов обновлены validators/query tools.
- [ ] Freshness/consistency checks индексов проходят.
- [ ] Если изменяется ingestion/compaction логика, описаны TTL/dedupe правила.

## 6. Validators & Tests (Acceptance Pack)
- [ ] `python3 -m unittest repos/packages/agent-os/tests/test_model_router.py`
- [ ] `python3 repos/packages/agent-os/scripts/routing_consistency_checker.py --json`
- [ ] `python3 repos/packages/agent-os/scripts/workflow_model_alias_validator.py --json`
- [ ] `python3 repos/packages/agent-os/scripts/skill_drift_validator.py --json`
- [ ] `python3 repos/packages/agent-os/scripts/swarmctl.py triage "..."`
- [ ] `python3 repos/packages/agent-os/scripts/swarmctl.py route "..."`
- [ ] `python3 repos/packages/agent-os/scripts/swarmctl.py doctor` (expected warns/fails are documented)
- [ ] (Опционально) `python3 repos/packages/agent-os/scripts/memory_query_adapter.py --json freshness-check`

## 7. Docs & Communication
- [ ] Обновлен соответствующий KI doc / architecture doc / policy note.
- [ ] Legacy references помечены как `compat` / `deprecated`, если актуально.
- [ ] Добавлен краткий changelog/summary с impact и remediation.
- [ ] Для wave cutover зафиксирован freeze window и rollback steps.

## 8. Post-Release / Post-Merge
- [ ] Проверен реальный `swarmctl` flow на одном типовом сценарии.
- [ ] Проверен `doctor` output на actionable remediation.
- [ ] При C3+ изменениях подготовлен KI capture / pattern capture.
- [ ] Отмечены оставшиеся known gaps и следующая волна cleanup.
