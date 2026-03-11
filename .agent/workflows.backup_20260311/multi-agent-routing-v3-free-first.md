---
description: "Agent OS v3 Free-First build (experimental): /neo planning, architecture council, mid-tier orchestration, Ralph loops for free-agent swarm"
---

# Multi-Agent Routing v3 Free-First (Experimental Build)

**Status:** Experimental / Opt-in only  
**Activation:** explicit workflow command `/neo` (or explicit user instruction)  
**Does not override:** `configs/rules/*`, `configs/tooling/*`, or `.agent/workflows/multi-agent-routing.md` unless separately approved

## 0. What This Build Is

Отдельный альтернативный workflow-build для Antigravity, ориентированный на:
- `free-first` исполнение (максимум работы бесплатными моделями)
- более сильную архитектурную рациональность через `консилиум` мнений
- среднюю по стоимости/скорости модель-оркестратор для координации роя
- циклы Ralph (`best-of-N`) для повышения качества без Premium по умолчанию

Этот файл задает **execution profile**, а не заменяет глобальные правила.

## 1. Internet Build Inspiration (Reference Pattern)

Этот build вдохновлен несколькими популярными паттернами из публичной экосистемы:

1. **Roo Code (mode-based workflow design)**
- идея разделения ролей/режимов (`Architect`, `Code`, `Debug`, `Ask`, custom modes)
- перенос в Antigravity как `/neo` planning-mode + role lanes
- Source: `https://github.com/RooCodeInc/Roo-Code`

2. **Cline (human-in-the-loop + tools + checkpoints mindset)**
- emphasis on tool orchestration, review loops, explicit control
- перенос в Antigravity как `mid-tier orchestrator + guarded swarm steps`
- Source: `https://github.com/cline/cline`

3. **GitHub Agentic Workflows (safe outputs / read-only-by-default CI pattern)**
- идея декларативного workflow + guardrails + audit trail
- перенос в Antigravity как `council packet`, `trace schema`, `diff-spec-only` при спорных шагах
- Sources:
  - `https://github.github.io/gh-aw/`
  - `https://github.blog/ai-and-ml/automate-repository-tasks-with-github-agentic-workflows/`

## 2. Core Idea of `/neo`

`/neo` — это **режим планирования и архитектурного консилиума**:

1. Собирает исследования и варианты решения несколькими агентами по разным направлениям.
2. Передает результаты более разумной архитектурной модели (Architect Council Judge).
3. Формирует консолидированное решение, roadmap и карту действий.
4. Передает реализацию рою бесплатных агентов.
5. Работой роя и циклами Ralph управляет отдельная `mid-tier` модель-оркестратор.

## 3. Role Model (Who Does What)

### 3.1 Architect Council Judge (Reasoning / Architecture)
**Role:** принимает консилиум, выбирает оптимальное решение, строит roadmap.

Recommended defaults (free-first):
- Primary: `$AGENT_MODEL_COUNCIL_PRIMARY`
- Fallback: `$AGENT_MODEL_COUNCIL_FALLBACK`

Responsibilities:
- synthesize multi-agent findings
- resolve architectural contradictions
- select implementation strategy
- produce phased roadmap and assignment map for worker swarm

### 3.2 Neo Orchestrator (Mid-Tier Coordinator)
**Role:** координирует бесплатных агентов, очереди задач, Ralph loops и quality gates.

Recommended defaults (mid-tier, low cost):
- Primary: `$AGENT_MODEL_ORCHESTRATOR_PRIMARY`
- Fallback: `$AGENT_MODEL_ORCHESTRATOR_FALLBACK`

Responsibilities:
- task decomposition (file-level when possible)
- assign roles to free agents
- run Ralph loop iterations and compare scores
- enforce stop conditions / escalation
- collect trace entries and retro inputs

### 3.3 Free Swarm Workers (Execution Lanes)
**Role:** реализация, проверки, генерация вариантов, быстрый review.

Suggested lanes (examples):
- `Builder A`: `$AGENT_MODEL_BUILDER_A` (logic-heavy code)
- `Builder B`: `$AGENT_MODEL_BUILDER_B` (UI / fast scaffolding / docs)
- `Builder C`: `$AGENT_MODEL_BUILDER_C` (code variants)
- `Reviewer`: `$AGENT_MODEL_REVIEWER`
- `Alternative Solver`: `$AGENT_MODEL_SOLVER`

Note:
- Фактический список моделей должен проверяться по локальным конфигам (`.agent/config/model_router.yaml`, local MCP/OpenRouter config).
- Если модели недоступны, Neo Orchestrator обязан выбрать доступные эквиваленты того же lane-type.

## 4. `/neo` Planning Workflow (Consilium Mode)

### Phase N1: Triage + Neo Activation
Trigger:
- explicit `/neo`
- или задача `C3-C5`, где пользователь просит research-first / architecture-heavy planning

Output (new packet, do not alter base `triage.md` strict JSON contract):
```json
{
  "neo": {
    "enabled": true,
    "objective": "string",
    "research_tracks": ["architecture", "security", "delivery", "cost", "dx"],
    "council_judge_model": "$AGENT_MODEL_COUNCIL_PRIMARY",
    "orchestrator_model": "$AGENT_MODEL_ORCHESTRATOR_PRIMARY",
    "worker_pool": ["..."],
    "ralph_loop_policy": {
      "enabled_for": ["C3", "C4", "C5"],
      "min_iterations": 3,
      "max_iterations": 7,
      "min_acceptable_score": 0.70,
      "min_score_delta": 0.05
    }
  }
}
```

Important:
- Не менять базовый контракт `.agent/workflows/triage.md`; `neo` packet хранится отдельно (`neo_council_packet.json` / section in report).

### Phase N2: Parallel Research Tracks (Free Agents)
Neo Orchestrator запускает 3-5 независимых треков:

1. `Architecture Track`
- candidate designs
- interfaces / contracts
- migration impact

2. `Security & Guardrails Track`
- secret handling
- unsafe defaults
- policy/rules conflict risk

3. `Delivery & Ops Track`
- rollout steps
- verification strategy
- observability / metrics / trace

4. `Cost & Routing Track`
- free-first feasibility
- escalation thresholds
- token/cost guardrails

5. `DX / Workflow Track` (optional)
- developer experience impact
- workflow friction
- skill reuse opportunities

6. `Revenue & Fit Track` (mandatory)
- Check L0 Money Filter compliance (buyer, channel, time-to-MVP, ROI)
- Result: `proceed` / `simplify` / `move_to_lab`
- Emit `revenue_gate_check` trace event

Each track produces:
- `facts`
- `assumptions`
- `options`
- `risks`
- `recommended path`

### Phase N3: Architecture Council (Consilium)
Architect Council Judge получает outputs всех треков и выполняет:

1. `Normalize`
- remove duplicates
- separate facts vs inferences

2. `Evaluate Options`
- correctness / maintainability / delivery speed / cost / risk
- Revenue Gate Rule: Apply Revenue Track findings (`move_to_lab` -> halt; `simplify` -> reduce scope; `proceed` -> continue).

3. `Select Strategy`
- primary option
- fallback option
- rejected options with reasons

4. `Produce Roadmap`
- phases
- milestones
- acceptance criteria
- free-worker assignments

Council output artifact:
- `neo_council_packet.json` (or markdown equivalent in report)

## 5. Free-First Swarm Execution (Managed by Mid-Tier Orchestrator)

После консилиума Neo Orchestrator запускает рой бесплатных агентов.

### Execution Rules
1. Work in small batches (`file-level` or `small-scope` tasks).
2. For `C3-C5`, use Ralph loop (`best-of-N`) before accepting an implementation.
3. Always keep one reviewer lane independent from builder lane.
4. Escalate only after objective stop conditions (not intuition).

### Ralph Loop Usage in This Build
Ralph loop is **not infinite in runtime**.
- Operational mode: bounded best-of-N loop
- Conceptual goal: continuous improvement

Default policy (aligned with `ralph-loop.md` but bounded):
- `min_iterations = 3`
- `max_iterations = 7`
- `min_acceptable_score = 0.70`
- `min_score_delta = 0.05`

Score weights (recommended):
- `correctness` = 0.35
- `speed` = 0.20
- `code_quality` = 0.20
- `token_efficiency` = 0.15
- `tool_success_rate` = 0.10

Selection rule:
- choose best `weighted_total`
- require reviewer lane confirmation before merge/apply

## 6. Escalation Policy (Free-First -> Mid/Strong)

### Path Escalation
1. `Free worker swap`
- If one free model fails 2 times, rotate to another free model in same lane.

2. `Ralph loop complete without acceptable score`
- If `max_iterations` reached and best score < threshold, Neo Orchestrator requests Architect Council re-plan.

3. `Architecture uncertainty remains high`
- Architect Council Judge may request a stronger reasoning model (non-free) only with explicit approval.

4. `Security-critical tasks (C5)`
- Require separate reviewer lane and explicit verification checklist even if score threshold is met.

## 7. Workflow Integration Map (Non-Conflicting)

This build is designed to integrate with existing files without replacing them:

- Uses: `.agent/workflows/triage.md`
- Uses: `.agent/workflows/ralph-loop.md`
- Uses: `.agent/workflows/self-learning-retro.md`
- Uses: `.agent/workflows/drift-validator.md`
- Coexists with: `.agent/workflows/multi-agent-routing.md`

Integration rule:
- `multi-agent-routing-v3-free-first.md` applies only when `/neo` is explicitly invoked.

## 8. Required Artifacts and Telemetry

### Trace / Metrics / Patterns
Use existing local artifacts:
- `configs/tooling/trace_schema.json`
- `configs/tooling/metrics_dashboard_template.json`
- `docs/ki/METRICS_DASHBOARD_V1_RU.md`
- `docs/patterns/KI_CAPTURE_TEMPLATE.md`
- `docs/patterns/PATTERN_TEMPLATE.md`

### Mandatory Trace Events (minimum)
- `neo_triage_activated`
- `neo_research_track_completed`
- `neo_council_decision`
- `ralph_iteration_scored`
- `ralph_best_selected`
- `neo_escalation`
- `retro_written`

## 9. `/neo` Output Contract (Human + Agent Digestible)

At planning completion, Neo build must produce:

1. `Council Summary`
- final architecture decision
- why chosen
- what rejected and why

2. `Execution Map`
- lane assignments by model
- Ralph loop policy
- verification checkpoints

3. `Roadmap`
- phase 1 / 2 / 3
- acceptance criteria per phase
- rollback points

4. `Risk Register`
- technical risks
- policy conflicts
- cost/rate-limit risks
- mitigation plan

5. `Free-First Viability`
- expected coverage by free models
- expected escalation triggers
- cost guardrails

## 10. Anti-Conflict Guardrails

To avoid breaking current Antigravity contracts:

1. Do not modify strict JSON output schema in `.agent/workflows/triage.md`.
2. Do not overwrite `multi-agent-routing.md`; keep this file as opt-in profile.
3. Do not hardcode non-canonical model aliases in machine-readable outputs.
4. Validate actual availability against local router/MCP configs before assignment.
5. If policy conflict is detected, emit `diff-spec` and stop auto-apply path.

## 11. Example `/neo` Command Intents

Examples:
- `/neo спланируй архитектуру нового data-scraping pipeline с free-first swarm и risk register`
- `/neo собери консилиум вариантов миграции роутера моделей без изменения текущих файлов`
- `/neo подготовь roadmap C4 фичи и раздай задачи бесплатным агентам по lane-модели`

## 12. Adoption Path (Recommended)

### Stage 1 (Safe Pilot)
- Use `/neo` for planning only (no auto execution)
- Produce council packet + roadmap + diff-spec

### Stage 2 (Controlled Execution)
- Enable Neo Orchestrator for `C3` tasks
- Ralph loop bounded to `3-5` iterations

### Stage 3 (Swarm Expansion)
- Enable `C4` free-worker swarm
- Mandatory trace + retro + drift validation at task close

