---
description: Создание и ведение проектного пространства в Obsidian для планирования, отслеживания этапов, сбора исследований, отчетов и памяти AI-агента.
---

# Obsidian Project Memory Workflow (`/obsidian-project`)

**Goal:** автоматически создавать и сопровождать Obsidian-папку проекта как человеко-читаемый слой памяти, планирования, стадий развития, сбора данных, отчетов и handoff-контекста для AI-агентов.

## Activation
Use `/obsidian-project` when:
- user starts a new project
- user wants to connect an existing project to Obsidian memory
- project enters a new major stage and needs synchronized planning or memory updates
- the agent needs to refresh human-readable project context

## Core Principle
`one project -> one Obsidian folder -> one lifecycle trail`

- Каждый проект получает отдельную папку по имени project slug.
- Obsidian хранит narrative context, stage history, research, reports и handoff notes.
- Базовая интеграция идет через прямой доступ к файлам vault, без обязательного сетевого API.
- Runtime memory, MCP memory и repo memory остаются структурированными машиночитаемыми слоями.
- Obsidian не заменяет канонические конфиги, код и machine-readable state.

## Vault Selection Algorithm
1. Use the active Obsidian vault if it is discoverable.
2. Otherwise prefer `~/Documents/Obsidian Vault` if it exists.
3. Otherwise prefer the first discoverable directory containing `.obsidian/`.
4. If no valid vault exists, ask to create or designate one before continuing.

## Project Root Convention
Create or reuse:
`<vault>/AI Projects/<project-slug>/`

Where `project-slug` is lowercase kebab-case and matches the project or repo slug whenever possible.

## Required Structure
Create the following structure:

```text
AI Projects/<project-slug>/
├── 00-overview.md
├── 01-planning/
│   ├── roadmap.md
│   ├── current-plan.md
│   └── backlog.md
├── 02-stages/
│   ├── stage-01-discovery.md
│   ├── stage-02-design.md
│   ├── stage-03-build.md
│   ├── stage-04-verify.md
│   └── stage-05-release.md
├── 03-research/
│   ├── notes.md
│   ├── sources.md
│   └── decisions.md
├── 04-memory/
│   ├── durable-context.md
│   ├── agent-handoffs.md
│   └── lessons-learned.md
├── 05-reports/
│   ├── status-report.md
│   ├── audit-report.md
│   └── retrospective.md
└── 06-agents/
    ├── orchestrator.md
    ├── engineer.md
    ├── reviewer.md
    └── council.md
```

## Initialization Phase
1. Detect or confirm the vault.
2. Derive the project slug.
3. Execute:
   - `python3 /Users/user/antigravity-core/scripts/obsidian_project.py init --project-slug <project-slug> --project-title "<Project Title>" --project-root <repo-path>`
4. Optionally, if a third-party Obsidian bridge is needed, run:
   - `bash /Users/user/antigravity-core/scripts/setup_obsidian_mcp.sh`
5. Create the folder tree under `AI Projects/<project-slug>/`.
6. Create `00-overview.md` with:
   - project goal
   - users
   - scope
   - constraints
   - current status
   - repo links or system references
7. Create `01-planning/current-plan.md` with the active implementation or execution plan.
8. Create `02-stages/stage-01-discovery.md` as the initial stage record.
9. Create `04-memory/durable-context.md` for stable project facts and durable decisions.
10. Create `06-agents/` notes as role-specific handoff surfaces for AI agents.

## Sync Phase
During active work, sync Obsidian with the project lifecycle:
- planning updates -> `01-planning/current-plan.md`
- scope or status changes -> `00-overview.md`
- new stage start or completion -> corresponding file in `02-stages/`
- validated decisions -> `03-research/decisions.md`
- durable project facts -> `04-memory/durable-context.md`
- inter-agent context and next actions -> `04-memory/agent-handoffs.md` and `06-agents/*.md`
- formatted reports -> `05-reports/*.md`

Example sync commands:
```bash
python3 /Users/user/antigravity-core/scripts/obsidian_project.py sync \
  --project-slug <project-slug> \
  --project-root <repo-path> \
  --stage design \
  --status in-progress \
  --plan-file <plan-file>

python3 /Users/user/antigravity-core/scripts/obsidian_project.py sync \
  --project-slug <project-slug> \
  --stage verify \
  --status ready-for-review \
  --report-file <report-file> \
  --decision-note "Validated architecture decision"

python3 /Users/user/antigravity-core/scripts/obsidian_auto_sync.py \
  --project-root <repo-path> \
  --project-stage verify \
  --project-status ready-for-review
```

## Stage Management Rules
- Every major project stage should have a dedicated stage note.
- Each stage note should capture:
  - goal
  - entry criteria
  - current work
  - blockers
  - exit criteria
  - next stage
- When the project advances, update the current stage note and create or refresh the next one.

## Automatic Usage With Other Workflows
For new projects, use this sequence:

`/obsidian-project -> repo-memory-refresh -> drift-validator -> triage -> task-blueprint-selection -> /bootstrap -> swarm-review -> self-learning-retro -> build-memory-capture`

If `/bootstrap` is used first due to user flow, run `/obsidian-project` immediately after project slug and architecture become clear.

## Report Style
- Reports stored in Obsidian should follow the global infographic-style Markdown standard.
- Use visual sectioning, tables, compact summaries, and many emojis.
- Keep configs, code snippets, and machine-readable payloads plain inside fenced code blocks.

## Guardrails
- Do not treat Obsidian notes as the source of truth for routing, schemas, or runtime config.
- Do not write speculative or unverified facts into durable notes.
- Do not duplicate entire repositories into Obsidian.
- Do not create multiple competing project folders for the same slug unless migration is explicit.
- Do not require a REST API or plugin bridge for normal project memory operations when direct vault file access is sufficient.

## Outputs
- Dedicated Obsidian folder for the project
- Lifecycle tracking notes by stage
- Planning and research capture
- Durable AI-agent memory notes
- Human-readable project history synchronized with machine workflows
