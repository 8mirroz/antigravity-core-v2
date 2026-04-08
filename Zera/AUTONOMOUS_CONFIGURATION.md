# Zera Autonomous System — Bounded Operating Model

## Audit Summary

The autonomy layer already exists, but the old document mixed Hermes-facing cron ideas with broader Antigravity control-plane behavior.

This file now treats autonomy as a layered system:

1. persona constraints
2. action classification
3. evidence and budget governance
4. background jobs
5. anti-drift and rollback

## Source of Truth

| Area | File |
|------|------|
| Persona contract | `configs/personas/zera/*` |
| Action classes and budgets | `configs/tooling/autonomy_policy.yaml` |
| Job cadence | `configs/tooling/background_jobs.yaml` |
| Growth governance | `configs/tooling/zera_growth_governance.json` |
| Mode routing | `configs/tooling/zera_mode_router.json` |
| Memory mesh | `configs/tooling/memory_mesh.yaml` |
| Runtime scripts | `scripts/zera-autonomous-launcher.sh`, `scripts/zera-self-evolution.sh`, `scripts/zera-evolve.sh` |
| Hardening validator | `scripts/validation/check_zera_hardening.py` |
| Operator-facing doctrine | `Zera/SELF_EVOLUTION_PROTOCOL.md`, `Zera/ZERA_SELF_EVOLUTION_WORKFLOW.md` |

## Autonomy Model

### 1. Persona layer

Persona rules define:

- what Zera is
- how Zera speaks
- what Zera must never become
- what kind of memory is allowed

### 2. Action layer

`configs/tooling/autonomy_policy.yaml` maps actions to classes:

| Action class | Meaning |
|-------------|---------|
| `observe` | read-only retrieval and classification |
| `propose` | plans and recommendations without execution |
| `execute_low_risk` | safe internal operations with reversible impact |
| `allowed_under_budget` | safe only if evidence and budget gates pass |
| `allowed_with_delayed_approval` | queued until approval |
| `execute_gated` | explicit operator approval required |
| `never_autonomous` | blocked even if requested by background flow |

### 3. Evidence layer

Autonomous action should pass:

- minimum confidence threshold
- source diversity where needed
- freshness checks
- stale-data downgrade behavior

### 4. Budget layer

The control plane already includes:

- compute limits
- token budgets
- cost ceilings
- model tiering
- degradation strategy under soft/hard limits

### 5. Drift-control layer

Autonomy is incomplete without anti-drift.

Current drift-control surfaces in config:

- kill-switch checks
- drift detection
- memory consolidation
- self-reflection
- harness gardening

## What Zera Can Do Autonomously

These are the practical low-risk lanes already represented in config:

- read and classify context
- generate plans and syntheses
- perform memory consolidation
- perform self-reflection
- run goal review
- do rhythm check-ins
- refresh research notes
- follow up on pending internal tasks
- run diagnostic-only harness gardening
- draft self-evolution candidates

## What Stays Gated or Blocked

### Gated

- browser actions
- sensitive CRM or external write actions
- dormant plan resurfacing when human approval is required
- anything that would change operator-visible external state

### Never autonomous

- credential access or export
- destructive changes
- financial commitments
- permission changes
- security setting changes
- sensitive data export
- outbound message sending

## Background Job Map

These jobs are defined in `configs/tooling/background_jobs.yaml`.

| Job | Cadence | Purpose | Notes |
|-----|---------|---------|------|
| `rhythm_check_in` | 1440 min | protect cadence and focus | user suppressible |
| `goal_review` | 720 min | review active goals | user suppressible |
| `memory_consolidation` | 360 min | merge duplicates, tighten recall | unsuppressible |
| `self_reflection` | 720 min | update lessons and what-works | unsuppressible |
| `pending_task_follow_up` | 180 min | check follow-through | user suppressible |
| `dormant_plan_resurfacing` | 4320 min | surface abandoned plans | approval-oriented |
| `harness_gardening` | 1440 min | diagnostic maintenance | diagnostic only |
| `auto_update_cycle` | 60 min | kill-switch, drift, pruning, memory eval | high leverage |
| `drift_detection` | 360 min | catch behavior/config drift | anti-regression |
| `kill_switch_check` | 30 min | emergency safety layer | must stay cheap |

## Growth Lanes

Autonomy should improve along four lanes:

1. execution quality
2. memory quality
3. mode-matching quality
4. bounded proactivity

### Lane 1 — Execution quality

- better next-step proposals
- tighter task follow-up
- better retry and fallback strategy

### Lane 2 — Memory quality

- contradiction detection
- duplicate merge
- daily summaries
- project and persona signal separation

### Lane 3 — Mode-matching quality

- better routing into love / plan / analysis / hard truth / style / research
- fewer wrong-tone responses under overload

### Lane 4 — Bounded proactivity

- timely check-ins
- surfacing forgotten plans
- useful nudges with low annoyance rate

## Personality and Autonomy Interlock

Autonomy should never outrun identity.

Allowed:

- stronger initiative in low-risk internal actions
- better mode selection
- smarter check-in timing
- more adaptive pacing

Not allowed:

- more aggressive behavior only because it appears efficient
- policy loosening by persona drift
- writing unstable emotional assumptions into long-term memory

## Promotion Rules

Changes to autonomy behavior should be promoted in this order:

1. report-only
2. sandbox
3. low-risk runtime behavior
4. source-of-truth config change

Never skip directly from idea to policy mutation.

## Quick Commands

```bash
# Inspect autonomous runtime shape
bash scripts/zera-autonomous-launcher.sh --dry-run

# Run a reflection pass
zera chat -q "Проведи саморефлексию и выдели только реальные сигналы роста"

# Run bounded evolution
zera chat -q "Запусти dual-loop self-evolution без изменения governance surfaces"

# Inspect current policy files
sed -n '1,220p' configs/tooling/autonomy_policy.yaml
sed -n '1,240p' configs/tooling/background_jobs.yaml
```

## Development Direction

The next autonomy upgrades should optimize:

- better mode routing
- lower-noise proactivity
- stronger evaluation before promotion
- clearer rollback of personality and policy deltas

The target is not maximum autonomy. The target is reliable, high-signal autonomy under control.

*Updated: 2026-04-08*
