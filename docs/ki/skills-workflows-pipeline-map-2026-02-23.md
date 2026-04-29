# SKILLS_WORKFLOWS_PIPELINE_MAP_2026-02-23

Дата: 2026-02-23
Статус: Wave 0 inventory

## Цель
Описать фактический pipeline:
`configs/skills/*` + `ACTIVE_SKILLS.md` + `.agent/skills` + `workflow_sets.active.json` + validators + doctor`

## Pipeline (as-is)

### 1. Skill source layer (authoring)
- Каталог: `configs/skills/*`
- Активный список: `configs/skills/ACTIVE_SKILLS.md`
- Источник парсинга: `repos/packages/agent-os/scripts/active_set_lib.py::parse_active_skills_md`

### 2. Publish layer (runtime copy)
- Команда: `python3 repos/packages/agent-os/scripts/swarmctl.py publish-skills`
- Публикует в: `.agent/skills/`
- Генерирует manifest: `.agent/skills/.active_set_manifest.json`
- Проверка хешей: `sha256_tree()` в `active_set_lib.py`

### 3. Workflow routing layer
- Файл: `.agent/config/workflow_sets.active.json`
- Определяет:
  - `path_mapping` (`C1..C5` -> workflow set)
  - `explicit_modes` (`/neo`, `/audit`, `/bootstrap`, ...)
  - `always_run_preflight`, `always_run_post_c3_plus`
  - `sequence_paths`, `post_action_paths` для каждого workflow set
- Реальные workflow files: `.agent/workflows/*.md` (symlink на `repos/workflows/.../.agent/workflows`)

### 4. Runtime checks / validators
- `swarmctl doctor` — v4 configs + skills manifest/hash + routing sanity
- `routing_consistency_checker.py` — v4 routing/model alias + compat drift
- `skill_drift_validator.py` — active/config/published skill drift
- `workflow_model_alias_validator.py` — active workflows/skills alias hygiene

## Текущий снимок (по validators)
- `workflow_model_alias_validator.py`:
  - active workflows scanned: 13
  - active skill markdown files scanned: 48
  - unknown aliases: 0
  - hardcoded model IDs in active workflows/skills: 0
- `skill_drift_validator.py`:
  - severity: `warn`
  - routing refs mention unpublished `brainstorming`
  - external HF skills referenced but intentionally unpublished by default
  - `config_skills_unpublished`: `brainstorming`, `using-superpowers`, `writing-skills`
- `swarmctl doctor` currently may fail on manifest/hash drift (example: `react-doctor-analyzer`, `ui-premium` hash mismatch) and now prints remediation commands

## Основные точки потерь скорости/стабильности
1. Publish drift (`configs/skills` changed, `.agent/skills` not republished)
2. Manifest/hash drift after manual edits in `.agent/skills`
3. Неявная семантика статусов skill state (`configured` vs `published` vs `loaded`)
4. Workflow references могут жить дольше, чем изменения alias policy (если нет validator gate)

## Нормализованная модель статусов (для Wave 2)
- `configured`: skill указан в `ACTIVE_SKILLS.md`
- `published`: skill присутствует в `.agent/skills` и в manifest
- `loaded`: runtime/agent фактически использует опубликованный skill в текущем запуске

## Рекомендуемый операционный цикл
1. Правка `configs/skills/*` / `ACTIVE_SKILLS.md`
2. `swarmctl publish-skills`
3. `swarmctl doctor`
4. `workflow_model_alias_validator.py --json` (или как часть doctor gate)
5. Merge / handoff
