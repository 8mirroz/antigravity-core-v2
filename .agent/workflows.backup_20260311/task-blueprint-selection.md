---
description: Select the most effective task-specific architecture, stack, rules, skills, sources, and repos using Antigravity memory
---

# Task Blueprint Selection Workflow (Agent OS v3)

**Goal:** для конкретной задачи выбрать наиболее эффективный blueprint:
- архитектура исполнения (single / quality / swarm / neo-consilium / polyglot)
- стек
- правила
- скиллы
- источники
- репозитории

с приоритетом:
1. максимальная скорость
2. максимальная бесплатность
3. стабильность и воспроизводимость

## Inputs
- User task (text)
- Constraints (deadline, budget, platform, language, env)
- Optional:
  - `project_slug`
  - `must_use_repo`
  - `must_avoid_stack`

## Output (required)
- `Task Blueprint` (JSON + RU summary)
- `Execution profile`
- `Repo shortlist with aliases`
- `Rules/skills load list`
- `Risk register`
- `Action plan`

## Phase 1. Triage
1. Classify by `T1..T7` and `C1..C5` using:
   - `configs/rules/TASK_ROUTING.md`
   - `.agent/workflows/triage.md`
2. Determine execution path:
   - `fast` / `quality` / `swarm`
   - or `/neo` (if architecture-heavy / research-first / C3+)
   - or `/polyglot` (if multi-language lanes or best-of-stack comparison improves speed)
   - overlay `/bootstrap` for new project creation (guided template-driven setup through first run/admin baseline)

## Phase 2. Load Mandatory Governance
Always load:
- `RULES.md`
- `configs/rules/WORKSPACE_STANDARD.md`
- `configs/rules/AGENT_ONLY.md`
- `configs/rules/TASK_ROUTING.md`
- `configs/rules/SECURITY_RULES.md`

Load conditionally:
- `configs/rules/ENGINEERING_STANDARDS.md` (implementation)
- `docs/rules/UI_STANDARDS.md` (T6 / UI work)
- `docs/guides/WORKFLOW_STANDARD.md` (workflow-heavy tasks)

## Phase 3. Query Memory (speed-first)

### 3.1 Repo memory catalog (fast navigation)
```bash
python3 repos/packages/agent-os/scripts/repo_memory_catalog.py --json query --limit 20
```

Domain-focused examples:
```bash
python3 repos/packages/agent-os/scripts/repo_memory_catalog.py --json query --domain packages --limit 10
python3 repos/packages/agent-os/scripts/repo_memory_catalog.py --json query --domain skills --limit 10
python3 repos/packages/agent-os/scripts/repo_memory_catalog.py --json query --domain mcp --limit 10
```

### 3.2 Build memory library (best combos/settings/algorithms)
```bash
python3 repos/packages/agent-os/scripts/build_memory_library.py --json query --limit 20
```

Targeted examples:
```bash
python3 repos/packages/agent-os/scripts/build_memory_library.py --json query --problem-type T3 --limit 10
python3 repos/packages/agent-os/scripts/build_memory_library.py --json query --tag free-first --limit 10
```

## Phase 4. Select Architecture (execution model)

### A. Fast Blueprint (default for C1-C2)
Use when:
- local change
- low uncertainty
- minimal integration risk

Shape:
- single free worker
- self-verify
- optional reviewer if user-facing/security-sensitive

### B. Quality Blueprint (default for C3)
Use when:
- multiple files/integration touchpoints
- correctness matters more than raw speed

Shape:
- planner/coder + reviewer split
- bounded Ralph loop (`3-5`) for risky edits
- mandatory retro capture for reusable learnings

### C. Swarm Blueprint (C4-C5)
Use when:
- architecture/data/UI/security interact
- many files / coordination overhead

Shape:
- architect -> executors -> reviewer -> verification
- file-level tasks
- strict checkpoints

### D. Neo Consilium Blueprint (`/neo`)
Use when:
- task asks for research/architecture options
- strategy choice is unclear
- user explicitly requests best architecture

Shape:
- parallel research tracks (free agents)
- architecture council judge
- mid-tier orchestrator controls free swarm
- bounded Ralph loop for execution lanes

### E. Polyglot AutoEvo Blueprint (`/polyglot`)
Use when:
- task can be split into language-specialized lanes (UI/API/automation/data/perf)
- fastest solution requires parallel workers in different stacks
- user asks to reuse/adapt best-known researched patterns

Shape:
- language-agnostic kernel extraction
- lane scoring (`language + principle + role`)
- standardized cross-agent handoff packets
- mid-tier orchestrator + free worker swarm
- memory promotion of successful lane combinations

## Phase 5. Select Stack (task-optimized)

Use priority order:
1. Existing project stack (avoid unnecessary migration)
2. Antigravity global rules/defaults
3. Fastest reusable internal repo/template
4. Free-first operational feasibility

### Suggested default stack mapping (with conflict handling)

#### T6 (Design/UI)
- Prefer: `TypeScript + Tailwind + UI standards + existing design system assets`
- Load:
  - `docs/rules/UI_STANDARDS.md`
  - `templates/design/*`
  - `repos/packages/design-system`

#### T7 (Telegram)
- If TS/JS project or speed-to-MVP webapp path:
  - `grammY` + Telegram Mini App templates
- If Python backend/bot constraints dominate:
  - `aiogram 3.x`
- Must detect and report rules conflict if both are suggested by sources.

#### T5 (Research/Data/Scraping)
- Prefer: `Python + httpx + selectolax` (per global rule)
- Escalate to browser automation only if required.

#### T3/T4 (General web/app/backend)
- Prefer existing repo stack.
- If greenfield:
  - Next.js + TypeScript + Tailwind (web)
  - package in `repos/packages` for shared logic

## Phase 6. Select Rules and Skills (minimal effective load)

### Rules load strategy
- `mandatory_core_rules` (always)
- `domain_rules` (task-specific)
- `quality/security_rules` (when risk > low)

### Skills load strategy
- Only from `.agent/skills/`
- Choose smallest set that covers the task
- Prefer published skills over config-only references

Recommended examples:
- `T2 FIX`: `systematic-debugging`, `verification-before-completion`
- `T3 IMPLEMENT`: `executing-plans`, `verification-before-completion`
- `T4 ARCHITECT`: `writing-plans`, `dispatching-parallel-agents`, `subagent-driven-development`
- `T6 DESIGN`: `ui-premium`, `design-system-architect`, `visual-intelligence`
- `T7 TELEGRAM`: `telegram-bot`, `telegram-miniapp`, `telegram-payments` (if payments)

## Phase 7. Select Sources and Repositories

### Source priority (speed + reliability)
1. Local rules / configs (`configs/rules/*`, `configs/tooling/*`)
2. Local workflow/docs (`.agent/workflows/*`, `docs/ki/*`, `docs/guides/*`)
3. Build memory library (best combos / proven patterns)
4. Repo memory catalog (fast repo routing via aliases)
5. Specific repo internals (`repos/*/*`)
6. External references (only if explicitly needed / allowed)

### Repo shortlist strategy
Return:
- `primary_repo`
- `supporting_repos` (2-5)
- `aliases` (compact + path alias)
- `why_selected`

## Phase 8. Score and Choose Blueprint

Compute `Task Blueprint Fit Score` (0-100):
`0.25*TaskMatch + 0.20*Speed + 0.20*FreeCoverage + 0.15*Stability + 0.10*Reusability + 0.10*OperationalSimplicity`

Each factor is `0-10`.

Definitions:
- `TaskMatch`: насколько blueprint соответствует типу задачи и ограничениям
- `Speed`: expected time-to-first-correct-result
- `FreeCoverage`: доля работы, закрываемая free models/tools
- `Stability`: ожидаемая воспроизводимость / низкий flake risk
- `Reusability`: повторное использование repo/skills/patterns
- `OperationalSimplicity`: сложность запуска и координации

Return minimum:
- `primary_blueprint`
- `fallback_blueprint`
- `why_not_others`

## Phase 9. Emit Task Blueprint

Required sections:
1. RU summary
2. JSON blueprint contract
3. Repo shortlist with aliases
4. Rules and skills load list
5. Risks and mitigations
6. Step-by-step action plan

## Guardrails
- Do not mutate configs/rules while selecting blueprint
- Mask secrets if local configs are inspected
- If policy conflict detected, emit `diff-spec` proposal and continue with explicit assumption
- Prefer evidence from memory indexes and trace-backed entries over intuition
