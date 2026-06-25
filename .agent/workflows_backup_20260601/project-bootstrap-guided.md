---
description: Guided template-driven project bootstrap from architecture/stack selection to launch and admin baseline with user checkpoints
---

# Project Bootstrap Guided Workflow (`/bootstrap`)

**Goal:** автоматически (но контролируемо) собирать новый проект из шаблонов:
- выбрать архитектуру и стек,
- развернуть scaffold,
- настроить окружение,
- довести до локального запуска,
- сформировать admin baseline,
- зафиксировать решения в памяти.

## Activation
Use `/bootstrap` when:
- user asks to create a new project from scratch
- user wants template-driven setup with guided checkpoints
- user needs architecture+stack+launch+admin plan, not just code snippets

## Core Principle
`automation with checkpoints`
- Agent proposes and executes steps.
- User confirms at critical boundaries.
- All architectural decisions are captured (ADR + memory).

## Inputs (mandatory)
- User goal and constraints
- `.agent/config/workflow_sets.active.json`
- `configs/tooling/project_bootstrap_template_catalog.json`
- `configs/tooling/project_bootstrap_contract.json`
- `.agent/workflows/task-blueprint-selection.md`
- `.agent/workflows/polyglot-autoevo-routing.md` (if multi-language split is beneficial)
- `docs/adr/ADR_TEMPLATE.md`
- `repos/packages/agent-os/scripts/bootstrap_env.sh`

## Outputs (required)
1. `Bootstrap Plan Packet` (JSON by contract)
2. `ADR draft` (if architecture choice is non-trivial)
3. `Scaffold command plan` (safe, reviewable)
4. `Runbook (launch + admin)`
5. `Memory capture plan`

## Phase 0. Preflight
1. Run preflight memory + integrity:
   - `repo-memory-refresh`
   - `drift-validator`
2. Run `triage` + `task-blueprint-selection`
3. Decide execution path:
   - simple single-stack -> `fast/quality`
   - multi-lane or best-of-stack -> `polyglot`
   - architecture uncertainty -> `/neo` for council first, then continue `/bootstrap`

## Phase 1. Discovery (User-guided)
Collect minimum required inputs with user checkpoints:
- project goal (what it should do)
- target users
- platform(s)
- delivery deadline
- budget mode (`free-first` default)
- preferred/forbidden languages/frameworks
- deployment target (local/VPS/cloud)
- admin expectations (logs/backups/monitoring)

Output:
- normalized `project_goal`
- `constraints`
- initial archetype candidates

## Phase 2. Archetype + Template Selection
1. Match task to `archetype` in `project_bootstrap_template_catalog.json`
2. Load only relevant template docs (`TEMPLATE.md`)
3. Build `2-3` template candidates
4. Score using priorities:
   - speed
   - free coverage
   - stability
   - admin simplicity
   - fit to user constraints
5. User checkpoint: approve `primary + fallback template`
6. If this is a new project, run `/obsidian-project` as soon as the project slug is known.

## Phase 2.5: Skill Pack Installation
1. Match selected template to skill pack in `configs/tooling/skill_packs.json`
2. Load skill pack definition
3. Present skill pack contents:
   - Core skills (auto-install)
   - Recommended skills (user selects)
   - Optional skills (available on demand)
   - Rules to install
4. User checkpoint: approve skill pack installation
5. Execute `/skill-install` workflow:
   - Install approved skills to `.agent/skills/active/`
   - Install rules to `.agent/rules/`
   - Create installation manifest
   - Update workspace configuration
6. Validate installation and admin baseline coverage

## Phase 3. Architecture and Stack Decision
1. Build architecture plan:
   - single-stack / quality / polyglot lanes
2. If non-trivial tradeoffs exist, draft ADR using `docs/adr/ADR_TEMPLATE.md`
3. Define stack plan:
   - frontend/backend/data/ops
   - env/deploy implications
4. User checkpoint: approve architecture and stack

## Phase 4. Scaffold Plan (Reviewable before execution)
1. Generate command plan from selected template setup steps
2. Add Antigravity-specific additions:
   - trace/metrics hooks (if applicable)
   - memory capture workflow hooks
   - Obsidian project memory hooks
   - repo aliases / sources references
3. Produce `Scaffold command plan` with:
   - commands
   - files expected
   - rollback notes
4. User checkpoint: approve command execution

## Phase 5. Environment Bootstrap
1. Create/configure `.env` from `.env.example` where applicable
2. Apply `SECRETS PROTECTION` rules (no plaintext output of secrets)
3. Run bootstrap helper (if relevant):
   - `bash repos/packages/agent-os/scripts/bootstrap_env.sh`
4. Install dependencies and initialize services (DB, migrations, etc.)
5. User checkpoint: confirm env values and deployment target decisions

## Phase 6. Launch to First Run
1. Execute run commands from template/setup plan
2. Perform smoke checks:
   - app starts
   - healthcheck endpoint/page works
   - critical flow opens
3. If fail -> use `error-healing` with bounded retries
4. User checkpoint: confirm first-run behavior

## Phase 7. Admin Baseline (операционка)
Create minimal admin runbook and baseline automation:
- healthchecks / status command
- log locations / log rotation guidance
- backup policy (DB/files/config)
- migration/update steps
- restart/rollback steps
- maintenance tasks (cron/systemd/manual)
- security checklist (secrets, access, webhooks)

If project is multi-service, emit per-service admin section.

## Phase 8. Handoff and Self-Optimization
1. Save architecture/build combo into Build Memory Library (`candidate`)
2. Create KI capture + optional pattern capture
3. Refresh repo memory if new repo created
4. Emit handoff packet for next agent (dev/reviewer/admin)
5. Propose improvements as diff-spec (no auto policy mutation)

## Recommended sequence with other workflows
`/obsidian-project -> repo-memory-refresh -> drift-validator -> triage -> task-blueprint-selection -> (/neo optional) -> /bootstrap -> (polyglot-autoevo-routing if needed) -> swarm-review -> self-learning-retro -> build-memory-capture`

## Notes
- `/bootstrap` is a guided mode on top of execution paths (`fast|quality|swarm|neo|polyglot`), not a replacement for them.
- Keep user checkpoints at template selection, architecture approval, scaffold execution, and first run.
