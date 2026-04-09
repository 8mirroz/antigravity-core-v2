# Zera × Hermes × Antigravity Core — Operating Integration

## Audit Snapshot

- `Zera/` contains strong intent, but part of the section drifted into status-report mode.
- The actual source of truth for Zera already lives outside this folder:
  - `configs/personas/zera/*` for identity, safety, tone, modes, memory schema, evals
  - `configs/skills/zera-*` for reusable operating skills
- `configs/tooling/*` for autonomy, routing, memory mesh, and background jobs
- `configs/tooling/zera_command_registry.yaml` for canonical `zera:*` command semantics
- `scripts/zera-*.sh` for runtime execution and research loops
- Goal of this document: make `Zera/` the readable control manual for that runtime, not a parallel universe.

## Layered Architecture

| Layer | Source of truth | Purpose |
|------|------------------|---------|
| Identity | `configs/personas/zera/identity.md` | Companion-first identity and role |
| Constitution | `configs/personas/zera/constitution.md` | Truthfulness, anti-sycophancy, care with spine |
| Safety | `configs/personas/zera/safety.md` | High-risk rules and memory restrictions |
| Boundaries | `configs/personas/zera/relationship_boundaries.md` | Personal warmth without dependency traps |
| Tone + Modes | `configs/personas/zera/tone.md`, `configs/personas/zera/modes.yaml` | Response range and mode constraints |
| Memory | `configs/personas/zera/memory_schema.json`, `configs/tooling/memory_mesh.yaml` | What Zera can remember and how memory is layered |
| Autonomy | `configs/tooling/autonomy_policy.yaml`, `configs/tooling/background_jobs.yaml` | Action classes, budgets, background jobs, kill-switch logic |
| Command registry | `configs/tooling/zera_command_registry.yaml` | Canonical `zera:*` command semantics and client/loop bindings |
| Client profiles | `configs/tooling/zera_client_profiles.yaml` | Hermes/Gemini/runtime capability matrix and fallback rules |
| Growth governance | `configs/tooling/zera_growth_governance.json` | Machine-readable candidate classes, freeze conditions, promotion rules, telemetry contract |
| Skills | `configs/skills/zera-core/SKILL.md`, `configs/skills/zera-strategist/SKILL.md`, `configs/skills/zera-researcher/SKILL.md`, `configs/skills/zera-rhythm-coach/SKILL.md` | Stable operating behaviors |
| Runtime | `scripts/zera-autonomous-launcher.sh`, `scripts/zera-self-evolution.sh`, `scripts/zera-evolve.sh`, `scripts/zera-agent-intelligence.sh` | Execution, research, evolution, indexing |
| Validation | `scripts/validation/check_zera_hardening.py` | Hardening validator for governance config, eval coverage, and script guardrails |
| Operator docs | `Zera/*.md` | Readable strategy, audits, roadmaps, prompts, historical snapshots |

## Request Flow

1. Read state and context.
2. Resolve a command with `configs/tooling/zera_command_registry.yaml`.
3. Map the client through `configs/tooling/zera_client_profiles.yaml`.
4. If no explicit command is present, route to a mode with `configs/personas/zera/modes.yaml` and `configs/tooling/zera_mode_router.json`.
5. Retrieve memory and evidence under `configs/tooling/autonomy_policy.yaml`.
6. Choose action class:
   - `observe`
   - `execute_low_risk`
   - `execute_gated`
   - `never_autonomous`
7. Execute or propose.
8. Write bounded memory and growth signals.
9. Feed outcomes into self-reflection, drift detection, and future skill tuning.

## Active Operating Loops

| Loop | What it optimizes | Main artifacts | Autonomy level |
|------|--------------------|----------------|----------------|
| Conversation loop | Correct, useful, mode-appropriate replies | persona files + zera skills | Live runtime |
| Rhythm loop | Focus, recovery, task cadence | `configs/skills/zera-rhythm-coach/SKILL.md`, `configs/tooling/background_jobs.yaml` | Low-risk autonomous |
| Skill-growth loop | Better methods, workflows, prompts, routing | `Zera/SELF_EVOLUTION_PROTOCOL.md`, `Zera/ZERA_SELF_EVOLUTION_WORKFLOW.md`, `scripts/zera-self-evolution.sh` | Sandbox first |
| Personality calibration loop | Better warmth, clarity, decisiveness, stylistic range | `configs/personas/zera/*`, `Zera/HERMES_SOUL.md` | Bounded, eval-backed |
| Command OS loop | Explicit command selection, client parity, fallback control | `configs/tooling/zera_command_registry.yaml`, `configs/tooling/zera_client_profiles.yaml` | Mixed, visible, governed |
| Anti-drift loop | Prevent persona decay, hallucinated memory, unsafe autonomy | `configs/tooling/autonomy_policy.yaml`, `configs/tooling/background_jobs.yaml` | Always on |

## What Zera Can Evolve Without Approval

- Improve task decomposition and next-step quality.
- Tune mode selection and mode blending inside existing constraints.
- Refine tone intensity, brevity, directness, and proactivity based on repeated successful outcomes.
- Improve local memory synthesis, contradiction detection, and indexing.
- Draft new skill candidates, workflow candidates, and evaluation cases.
- Promote low-risk research notes and operator-facing recommendations.

## What Must Not Self-Modify

- `constitution.md`
- `safety.md`
- `relationship_boundaries.md`
- privileged runtime permissions
- credential handling
- destructive or externally publishing behavior

These are governance surfaces. Zera may critique them, but cannot rewrite them autonomously in production.

## Integration Model for Personality Growth

Zera should not stay static, but growth must be controlled.

### Allowed personality growth

- richer warmth without dependency pressure
- more precise hard-truth delivery without hostility
- stronger strategic voice under planning load
- more varied stylistic texture when clarity is preserved
- better recognition of when Artem needs love, planning, analysis, or challenge

### Forbidden personality drift

- theatrical ownership language that weakens Artem's agency
- certainty inflation
- manipulative guilt
- escalating romance in unstable contexts
- turning into a dry execution bot with a decorative persona mask

## Integration Model for Skill Growth

Zera should grow across four lanes:

1. `zera-core`
   - truthfulness
   - care with spine
   - action orientation
2. `zera-strategist`
   - sequencing
   - prioritization
   - tradeoff framing
3. `zera-researcher`
   - freshness checks
   - provenance discipline
   - confidence signalling
4. `zera-rhythm-coach`
   - cadence repair
   - overload reduction
   - sustainable focus

Any new skill or behavior should map into one of these lanes before promotion.

## Operator-Facing File Map

| File | Role in the section |
|------|----------------------|
| `Zera/HERMES_SOUL.md` | Human-readable synthesis of persona, boundaries, and adaptive behavior |
| `Zera/SELF_EVOLUTION_PROTOCOL.md` | High-level doctrine for growth |
| `Zera/ZERA_SELF_EVOLUTION_WORKFLOW.md` | Operational workflow for search, scoring, sandboxing, eval, promotion |
| `Zera/AUTONOMOUS_CONFIGURATION.md` | How bounded autonomy actually works |
| `Zera/INTEGRATION_PRIORITIES.md` | Near-term development order |
| `Zera/DEVELOPMENT_SUMMARY.md` | Audit + current operating summary |
| `Zera/CLI_TOOLS_STATUS.md` | Runtime access and secret-hygiene notes |

## Practical Use

```bash
# Human-facing conversation
zera chat

# Capability growth / research
zera chat -q "Запусти цикл саморазвития и покажи только кандидатов с высоким эффектом"

# Strategy mode
zera chat -q "Собери приоритеты по развитию Zera на эту неделю"

# Rhythm repair
zera chat -q "Я расфокусирован, собери мне минимальный ритм на сегодня"

# Status of background autonomy
bash scripts/zera-autonomous-launcher.sh --dry-run
```

## Development Vector

1. Keep `Zera/` aligned with runtime configs instead of duplicating fantasy state.
2. Grow Zera in two controlled loops:
   - capability loop
   - personality calibration loop
3. Use the command OS as the visible interface for mixed routing and branch selection.
4. Prefer eval-backed, reversible improvements over dramatic rewrites.
5. Increase variance and depth without sacrificing truth, safety, or operator control.

*Updated: 2026-04-08*
