---
created: 2026-04-08
source: /Users/user/projects/RIVO CONF/
type: project-config
tags: [project, agent-config, RIVO CONF]

# Project: RIVO CONF

## Agent Configs Found
- `/Users/user/projects/RIVO CONF/QWEN.md` (     260 lines)
- `/Users/user/projects/RIVO CONF/.qwen/PROJECT_SUMMARY.md` (     103 lines)
- `/Users/user/projects/RIVO CONF/contracts/openapi.v1.yaml` (     473 lines)
- `/Users/user/projects/RIVO CONF/governance/ownership-map.yaml` (      63 lines)
- `/Users/user/projects/RIVO CONF/.agent` (? lines)
- `/Users/user/projects/RIVO CONF/.agent/config/model_router.yaml` (      32 lines)
- `/Users/user/projects/RIVO CONF/AGENTS.md` (      92 lines)

## Key Files Content

### /Users/user/projects/RIVO CONF/AGENTS.md
```
# RIVO CONF — Правила мультиагентской разработки

## 1. Цель
Преобразовать исследовательский пакет RIVO Fix в production-кодовую базу через параллельную работу агентов без конфликтов по контрактам и файлам.

## 2. Приоритет источников истины
При противоречиях использовать порядок:
1. `research/RIVO_Fix_Configurator_Master_Pack/docs/00_INDEX.md`
2. `research/RIVO_Fix_Configurator_Master_Pack/docs/01_System_Architecture.md`
3. `research/RIVO_Fix_Configurator_Master_Pack/docs/02_Product_Model_Template.md`
4. `research/RIVO_Fix_Configurator_Master_Pack/docs/03_Constraint_DSL.md`
5. `research/RIVO_Fix_Configurator_Master_Pack/docs/04_Solution_Engine.md`
6. `research/RIVO_Fix_Configurator_Master_Pack/docs/05_CPQ.md`
7. `research/RIVO_Fix_Configurator_Master_Pack/docs/06_API_Contract.md`
8. `research/RIVO_Fix_Configurator_Master_Pack/docs/08_DB_Schema_and_Versioning.md`
9. `research/RIVO_Fix_Configurator_Master_Pack/docs/09_Roadmap.md`
10. `research/RIVO_Fix_Engineering_Model.md`

Если конфликт не снимается, создать решение в `governance/decisions/` до начала реализации.

## 3. Обязательные Skills
Использовать локальные skills по области задачи:
- `skills/rivo-multi-agent-orchestrator`
- `skills/rivo-product-modeling`
- `skills/rivo-constraint-engine`
- `skills/rivo-cpq-and-api`
- `skills/rivo-ui-3d-experience`
- `skills/rivo-quality-gates`

## 4. Топология агентов и маршрутизация (Adaptive Swarm)
- **Orchestrator** (GPT-5.2 / DeepSeek R1): план, зависимости, окна интеграции.
- **Product Modeling** (GPT-5.3-Codex / Cline FREE): схема каталога, атрибуты, справочники.
- **Constraint Engine** (GPT-5.2 / DeepSeek R1): сложная логика, DSL, explainable validation.
- **CPQ/API** (GPT-5.3-Codex): ценообразование, BOM, API-контракты.
- **UI/3D** (Claude Sonnet 4.5 / Gemini Flash): guided/reverse UX, состояния, mapping.
- **Quality Gates** (Haiku 4.5 / Sonnet 4.6): тесты, регрессии, merge/release-гейты.

**Правила маршрутизации (Path):**
- Рутинные правки (C1-C2) делают бесплатные модели (Fast Path).
- Специфичные фичи (C3) делает Codex + Haiku (Quality Path).
- Кросс-доменные архитектурные изменения (C4-C5) оркестрируются GPT-5.2 / DeepSeek R1 (Swarm Path).
- Opus 4.6 используется только вручную: по явному запросу пользователя для сложного плана/аудита.
- Gemini Pro 3.1 используется только вручную: по явному запросу пользователя для сложного плана/аудита.

Привязка владения путями описана в `governance/ownership-map.yaml`.
Порядок включения и handoff skills описан в `governance/skills-map.md`.

## 5. Правила владения (жесткие)
- У каждого типа артефактов один ответственный домен.
- Изменения чужого домена в рамках задачи запрещены без явного запроса.
- Любые изменения контрактов (`OpenAPI`, schema, DSL, snapshot) делаются до реализации.
- Ломающие изменения контракта требуют version bump и migration notes.

## 6. Протокол веток и PR
- Формат ветки: `agent/<domain>/<ticket-or-scope>`.
- PR по возможности только в рамках одного домена.
- Перед ревью выполнить rebase; после старта ревью не делать force-push.
- Прямые коммиты в `main` запрещены.

Обязательные проверки PR:
1. Совместимость контрактов.
2. Тесты домена.
3. Snapshot replay тест.
4. Lint/type checks.
5. Changelog по доменному изменению.

## 7. Процедура предотвращения конфликтов
1. Опубликовать intent: файлы, выходы, затронутые контракты.
2. Зарезервировать ownership в таск-трекере.
3. Слить контрактный PR до кодовых PR.
4. Сливать реализации в порядке зависимостей.
5. После каждой пачки merge запускать integration smoke.

## 8. Каденс интеграции
- Ежедневное окно интеграции: только полностью зеленые PR.
- Еженедельное окно стабилизации: только bugfix/hardening.
- Freeze перед релизом: 48 часов, только blocker-fixes.

## 9. Definition of Done (глобально)
Задача завершена только если:
- валидация/цена/BOM считаются на сервере,
- UI не позволяет невалидный выбор и объясняет причину,
- 3D получает только validated snapshot,
- тесты и документация обновлены,
- в snapshot сохранены version tags (`catalog/rules/pricing/assets`).

## 10. Запрещенные анти-паттерны
- Ценообразование во frontend.
- Constraint-логика внутри viewer.
- Disabled без объяснения причины.
- Изменение контракта без версии.
- Мультидоменные mega-PR без согласования orchestrator.
```

### /Users/user/projects/RIVO CONF/QWEN.md
```
# RIVO CONF — Project Context

## Project Overview

**RIVO CONF** is a multi-agent development system for building a product configurator (RIVO Fix) — a modular aluminum profile system for engineering communications structures (false walls, partitions, columns, installation modules).

The project enables parallel agent work across multiple domains without conflicts through:
- **Contract-first development** (OpenAPI, JSON Schema, DSL)
- **Domain ownership rules** with strict file path boundaries
- **Multi-agent orchestration** with task routing by complexity/type
- **Quality gates** (smoke, integration, regression, replay tests)

### Core Domains

| Domain | Responsibility | Key Outputs |
|--------|---------------|-------------|
| **Orchestrator** | Plan, dependencies, merge windows | `AGENTS.md`, `governance/**` |
| **Product Modeling** | Catalog schema, attributes, versioning | `models/catalog/**`, `models/attributes/**` |
| **Constraint Engine** | Rule DSL, validation, explainability | `models/rules/**`, `backend/engine/**` |
| **CPQ/API** | Pricing, BOM, snapshot, REST API | `contracts/openapi/**`, `backend/cpq/**` |
| **UI/3D** | Guided UX, viewer, validated snapshot mapping | `frontend/**`, `viewer/**` |
| **Quality Gates** | Tests, CI/CD, release gates | `tests/**`, `ci/**`, `scripts/**` |

---

## Directory Structure

```
RIVO CONF/
├── AGENTS.md                          # Multi-agent development rules (Russian)
├── package.json                       # Node.js dependencies (ajv, ajv-formats)
├── report.md                          # Research analysis & skills selection
├── configs/
│   ├── skills/
│   │   └── ACTIVE_SKILLS.md           # List of active skills for agents
│   └── tooling/
│       ├── model_routing.json         # Task type/complexity → model tier routing
│       ├── mcp_profiles.json          # MCP server profiles by task type
│       ├── model_providers.json       # Model tiers, budgets, providers
│       └── integration_contracts.json # Integration test contracts
├── contracts/
│   ├── openapi.v1.yaml                # OpenAPI 3.1 spec (validate, CPQ, export)
│   └── schemas/
│       └── rivo-config.schema.json    # Canonical config JSON Schema
├── governance/
│   ├── ownership-map.yaml             # Domain ownership by file paths
│   ├── skills-map.md                  # Skill triggers & handoff protocol
│   └── multi-agent-plan.md            # 12-week development plan
├── scripts/
│   ├── swarmctl.py                    # Multi-agent orchestration CLI
│   ├── active_set_lib.py              # Skills publishing utility
│   ├── publish_active_set.py          # Publish active skills to .agent/skills/
│   ├── run_smoke_checks.sh            # Smoke test runner
│   ├── run_integration_tests.sh       # Integration test runner
│   ├── run_regression_suite.py        # Regression test runner
│   └── export_*.py                    # DXF/IFC/PDF/Mapping export scripts
├── skills/                            # 36 specialized skills for agents
│   ├── rivo-multi-agent-orchestrator/
│   ├── rivo-product-modeling/
│   ├── rivo-constraint-engine/
│   ├── rivo-cpq-and-api/
│   ├── rivo-ui-3d-experience/
│   ├── rivo-quality-gates/
│   └── ... (generic skills: backend-architect, threejs-skills, etc.)
├── research/
│   ├── RIVO_Fix_Configurator_Master_Pack/docs/  # Consolidated docs (00-09)
│   ├── RIVO_Fix_Engineering_Model.md  # Engineering calculations & rules
│   ├── configurator_uiux_research.md  # UX research for configurators
│   └── ... (PDFs, DOCX, bundles)
├── ui/
│   └── index.html                     # UI prototype mock (Phase 4)
└── node_modules/
```

---

## Building and Running

### Prerequisites

- **Node.js** (for AJV validation)
- **Python 3.9+** (for scripts and agent-os)
- **Agent OS v2** dependencies (from `antigravity-core`)

### Setup

```bash
# Install Node dependencies
npm install

# Validate JSON Schema against sample data
node test_ajv.js

# Run swarmctl utilities
python scripts/swarmctl.py doctor
python scripts/swarmctl.py publish-skills
python scripts/swarmctl.py smoke
```

### Key Commands

| Command | Description |
|---------|-------------|
| `node test_ajv.js` | Validate `rivo-config.schema.json` against sample project |
| `python scripts/swarmctl.py doctor` | Validate configs, env, published skills |
| `python scripts/swarmctl.py publish-skills` | Publish ACTIVE_SKILLS.md to `.agent/skills/` |
| `python scripts/swarmctl.py smoke` | Run smoke checks (doctor, route, tool_runner, retriever) |
| `python scripts/swarmctl.py triage "<text>"` | Classify task text → (task_type, complexity, model_tier) |
| `python scripts/swarmctl.py route "<text>"` | Resolve full model route contract |
| `./scripts/run_smoke_checks.sh` | Quick smoke test after merges |
| `./scripts/run_integration_tests.sh` | Full integration test suite |
| `./scripts/run_regression_suite.py` | Regression test with snapshot replay |

---

## Development Conventions

### Contract-First Workflow

1. **Define contracts before implementation:**
   - JSON Schema (`contracts/schemas/`)
   - OpenAPI (`contracts/openapi.v1.yaml`)
   - Rule DSL (`models/rules/`)

2. **Breaking changes require:**
   - Version bump in contract
   - Migration notes in `governance/decisions/`
   - Orchestrator approval for cross-domain changes

### Branch & PR Strategy

- **Branch format:** `agent/<domain>/<ticket-or-scope>`
- **PR requirements:**
  1. Contract compatibility check
  2. Domain tests pass
  3. Snapshot replay test
  4. Lint/type checks
  5. Changelog for domain changes

### Task Routing (Adaptive Swarm)

Tasks are classified by **type** (T1-T7) and **complexity** (C1-C5):

| Complexity | Model Tier | Token Budget | Cost Budget |
|------------|-----------|--------------|-------------|
| C1 (trivial) | light | 10K | $0.15 |
| C2 (simple) | light | 20K | $0.30 |
| C3 (feature) | quality | 40K | $0.80 |
| C4 (arch) | reasoning | 80K | $2.50 |
| C5 (critical) | reasoning | 120K | $4.00 |

**Task Types:**
- T1: Config/dependencies
- T2: Bug fixes
- T3: Feature implementation
- T4: Architecture/refactor
- T5: Research/analysis
- T6: UI/UX
- T7: Telegram/Mini App/Payments

### Definition of Done

A task is complete only when:
- [ ] Validation/price/BOM calculated on server
- [ ] UI prevents invalid selection with explanation
- [ ] 3D receives only validated snapshot
- [ ] Tests and documentation updated
- [ ] Version tags saved (`catalog/rules/pricing/assets`)

---

## Key Artifacts

### Contracts

- **`contracts/openapi.v1.yaml`** — REST API for:
  - `POST /api/v1/solutions/generate` — Generate configuration
  - `POST /api/v1/configurations/validate` — Validate state
  - `POST /api/v1/cpq/calculate` — Calculate price + BOM
  - `POST /api/v1/exports/{pdf|dxf|ifc|rivo}` — Export deliverables

- **`contracts/schemas/rivo-config.schema.json`** — Canonical config schema:
  - `meta` (projectId, units, version)
  - `frame` (dimensions, studStep, origin, constraints)
  - `catalog` (items with article, category, material)
  - `elements` (scene graph with transform, geom, connections)
  - `bom` (lines with article, qty, uom)
  - `views` (front/side CAD/shaded projections)

### Governance

- **`governance/ownership-map.yaml`** — Domain ownership boundaries
- **`governance/skills-map.md`** — Skill triggers and handoff protocol
- **`governance/multi-agent-plan.md`** — 12-week roadmap with phases

### Research Documentation

Located in `research/RIVO_Fix_Configurator_Master_Pack/docs/`:

| Doc | Content |
|-----|---------|
| `00_INDEX.md` | Master pack overview |
| `01_System_Architecture.md` | Target architecture & roadmap |
| `02_Product_Model_Template.md` | Product model schema |
| `03_Constraint_DSL.md` | Rule DSL + explainable validation |
| `04_Solution_Engine.md` | Reverse configuration pipeline |
| `05_CPQ.md` | Pricing + BOM calculation |
| `06_API_Contract.md` | REST API specification |
| `07_UI_UX_Task_for_Agent.md` | UI/UX agent task specification |
| `08_DB_Schema_and_Versioning.md` | Snapshot versioning model |
| `09_Roadmap.md` | Enterprise roadmap |

---

## Anti-Patterns (Forbidden)

- ❌ Pricing logic in frontend
- ❌ Constraint logic inside viewer
- ❌ Disabled options without explanation
- ❌ Contract changes without version bump
- ❌ Multi-domain mega-PRs without orchestrator approval

---

## Skills System

The project uses **36 specialized skills** organized by domain:

### Core RIVO Skills
- `rivo-multi-agent-orchestrator` — Decomposition, dependencies, merge order
- `rivo-product-modeling` — Attributes, catalogs, version tags
- `rivo-constraint-engine` — DSL rules, explainability, auto-correct
- `rivo-cpq-and-api` — API contracts, pricing/BOM, snapshot persistence
- `rivo-ui-3d-experience` — Guided/reverse UX, viewer mapping
- `rivo-quality-gates` — Replay determinism, contract compatibility, E2E

### Supporting Skills
- `backend-architect`, `database-architect` — Server-side architecture
- `threejs-skills`, `3d-web-experience` — 3D viewer integration
- `openapi-spec-generation`, `api-design-principles` — Contract design
- `playwright-skill`, `test-automator` — E2E automation
- `tdd-orchestrator` — Test-driven development
- `context-driven-development`, `dispatching-parallel-agents` — Agent coordination

---

## Integration Cadence

- **Daily:** Integration window (green PRs only)
- **Weekly:** Stabilization window (bugfix/hardening only)
- **Pre-release:** 48-hour freeze (blocker fixes only)

---

## Related Files

- `test_ajv.js` — AJV validation test for JSON Schema
- `update_catalog.py` — Catalog update utility
- `ui/index.html` — Phase 4 UI mock with catalog rendering
- `report.md` — Skills selection analysis from research
```

### /Users/user/projects/RIVO CONF/.qwen/PROJECT_SUMMARY.md
```
The user wants me to analyze the conversation history and generate a comprehensive project summary in markdown format. Let me review what I know from the context provided:

1. This is the RIVO CONF project - a multi-agent development system for building a product configurator (RIVO Fix)
2. It's for modular aluminum profile systems for engineering communications structures
3. The project has specific domains, governance rules, and a skills-based agent system
4. There was an error about ACP integration not supporting interactive commands

Let me create a comprehensive summary based on the QWEN.md context and the conversation that occurred.# Project Summary

## Overall Goal
Build **RIVO Fix** — a modular aluminum profile product configurator for engineering communications structures (false walls, partitions, columns, installation modules) using a multi-agent development system with contract-first architecture.

## Key Knowledge

### Architecture & Domains
| Domain | Responsibility | Key Outputs |
|--------|---------------|-------------|
| Orchestrator | Plan, dependencies, merge windows | `AGENTS.md`, `governance/**` |
| Product Modeling | Catalog schema, attributes, versioning | `models/catalog/**`, `models/attributes/**` |
| Constraint Engine | Rule DSL, validation, explainability | `models/rules/**`, `backend/engine/**` |
| CPQ/API | Pricing, BOM, snapshot, REST API | `contracts/openapi/**`, `backend/cpq/**` |
| UI/3D | Guided UX, viewer, validated snapshot mapping | `frontend/**`, `viewer/**` |
| Quality Gates | Tests, CI/CD, release gates | `tests/**`, `ci/**`, `scripts/**` |

### Technology Stack
- **Node.js** — AJV validation, OpenAPI specs
- **Python 3.9+** — Scripts, agent orchestration (`swarmctl.py`)
- **Agent OS v2** — Multi-agent coordination (from `antigravity-core`)

### Contracts (Contract-First Development)
- `contracts/openapi.v1.yaml` — REST API spec (validate, CPQ, export)
- `contracts/schemas/rivo-config.schema.json` — Canonical config JSON Schema
- Breaking changes require: version bump, migration notes, orchestrator approval

### Task Routing (Adaptive Swarm)
| Complexity | Model Tier | Token Budget | Cost Budget |
|------------|-----------|--------------|-------------|
| C1-C2 | light | 10-20K | $0.15-0.30 |
| C3 | quality | 40K | $0.80 |
| C4-C5 | reasoning | 80-120K | $2.50-4.00 |

### Key Commands
```bash
npm install                          # Install Node dependencies
node test_ajv.js                     # Validate JSON Schema
python scripts/swarmctl.py doctor    # Validate configs, env, skills
python scripts/swarmctl.py smoke     # Run smoke checks
./scripts/run_smoke_checks.sh        # Quick smoke test after merges
```

### Anti-Patterns (Forbidden)
- ❌ Pricing logic in frontend
- ❌ Constraint logic inside viewer
- ❌ Disabled options without explanation
- ❌ Contract changes without version bump
- ❌ Multi-domain mega-PRs without orchestrator approval

## Recent Actions

### Session Context
- **Date:** Saturday, February 21, 2026
- **Working Directory:** `/Users/user/projects/RIVO CONF`
- **OS:** darwin (macOS)

### Issue Encountered
- **Error:** ACP integration does not support interactive slash commands (`/confirm`, `/approve`)
- **Cause:** Non-interactive mode cannot display action confirmation dialogs
- **Resolution:** Use CLI commands directly with `--yes` flags or run in terminal:
  ```bash
  python scripts/swarmctl.py doctor
  python scripts/swarmctl.py smoke
  ```

## Current Plan

### Development Roadmap (12-week plan in `governance/multi-agent-plan.md`)

| Phase | Status | Focus |
|-------|--------|-------|
| Phase 1-3 | [TODO] | Contract definition, catalog schema, constraint DSL |
| Phase 4 | [TODO] | UI prototype (`ui/index.html`), 3D viewer integration |
| Phase 5-6 | [TODO] | CPQ engine, API implementation, export pipelines |
| Phase 7-8 | [TODO] | Quality gates, E2E tests, CI/CD |

### Immediate Next Steps
1. [TODO] Run `python scripts/swarmctl.py doctor` to validate environment
2. [TODO] Verify active skills in `configs/skills/ACTIVE_SKILLS.md`
3. [TODO] Review research docs in `research/RIVO_Fix_Configurator_Master_Pack/docs/`
4. [TODO] Begin contract-first implementation per domain ownership map

### Integration Cadence
- **Daily:** Integration window (green PRs only)
- **Weekly:** Stabilization window (bugfix/hardening only)
- **Pre-release:** 48-hour freeze (blocker fixes only)

---

**Generated:** 2026-02-21 | **Project:** RIVO CONF | **Version:** Pre-alpha

---

## Summary Metadata
**Update time**: 2026-02-21T09:34:21.768Z 
```

