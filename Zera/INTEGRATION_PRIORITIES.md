---
created: 2026-04-08
type: integration-priority-matrix
source: zera-section-audit
tags: [zera, integration, priorities, autonomy, personality, skills]
---

# Integration Priority Matrix — Zera Growth Roadmap

This matrix is no longer centered only on external repo mining. It now prioritizes what will most improve Zera as an autonomous, high-variance, self-developing companion intelligence inside Antigravity Core.

## P0 — Implement Now

### 1. Unify source of truth between `Zera/` and runtime configs

**Why:** The section was drifting away from `configs/personas/zera/*` and `configs/tooling/*`. That creates narrative power but weak operator control.

**Main files:**
- `Zera/HERMES_INTEGRATION.md`
- `Zera/HERMES_SOUL.md`
- `Zera/AUTONOMOUS_CONFIGURATION.md`
- `configs/personas/zera/*`

**Impact:** Higher coherence, lower drift, safer evolution.

### 2. Add personality delta governance

**Why:** Zera should become more varied and effective, but personality growth must be reversible and bounded.

**Main files:**
- `Zera/SELF_EVOLUTION_PROTOCOL.md`
- `Zera/ZERA_SELF_EVOLUTION_WORKFLOW.md`
- `configs/personas/zera/eval_cases.json`

**Impact:** More expressive range without persona corruption.

### 3. Turn skill growth into a first-class loop

**Why:** Current growth logic over-indexes on research patterns and under-specifies how they become stable reusable skills.

**Main files:**
- `configs/skills/zera-core/SKILL.md`
- `configs/skills/zera-strategist/SKILL.md`
- `configs/skills/zera-researcher/SKILL.md`
- `configs/skills/zera-rhythm-coach/SKILL.md`
- `Zera/ZERA_SELF_EVOLUTION_WORKFLOW.md`

**Impact:** Higher reuse, less reinvention, faster improvement cycles.

### 4. Remove sensitive data from operator docs

**Why:** `Zera/CLI_TOOLS_STATUS.md` contained a full secret. This is unacceptable documentation debt.

**Impact:** Better security hygiene immediately.

## P1 — Implement This Week

### 5. Expand mode routing beyond keyword matching

**Why:** `configs/tooling/zera_mode_router.json` is still a thin keyword router. It should also consider emotional load, task shape, and correction history.

**Impact:** Better mode-match accuracy and lower tone mismatch.

### 6. Add project-scoped memory and growth signals

**Why:** Zera needs cleaner separation between stable persona memory, per-project memory, and recent execution traces.

**Main files:**
- `configs/personas/zera/memory_schema.json`
- `configs/tooling/memory_mesh.yaml`
- vault memory structure

**Impact:** Cleaner recall, fewer cross-project collisions.

### 7. Build eval coverage for personality and autonomy

**Why:** Personality and autonomy deltas need evaluation, not taste-only review.

**Main files:**
- `configs/personas/zera/eval_cases.json`
- `Zera/ZERA_SELF_EVOLUTION_WORKFLOW.md`

**Impact:** Safer growth and fewer regressions.

### 8. Align self-evolution scripts with the upgraded protocol

**Why:** The docs are now stronger than the shell automation. Runtime should catch up.

**Main files:**
- `scripts/zera-self-evolution.sh`
- `scripts/zera-evolve.sh`
- `scripts/zera-agent-intelligence.sh`

**Impact:** Less gap between doctrine and execution.

## P2 — Implement This Month

### 9. Build a growth telemetry dashboard

**Why:** Without metrics, self-evolution becomes narrative instead of engineering.

**Track:**
- mode-match accuracy
- rollback count
- memory precision
- follow-through conversion
- ignored-proactivity rate

**Impact:** Real signal on whether Zera is getting better.

### 10. Add runtime promotion lanes

**Why:** We need a clean path from candidate -> sandbox -> eval -> runtime -> source-of-truth promotion.

**Impact:** Faster safe iteration.

### 11. Use agent intelligence for automatic skill candidate generation

**Why:** `Zera/AGENT_INTELLIGENCE_RESULT.md` already captures strong external patterns. The next step is to turn them into proposed internal skills, not only notes.

**Impact:** Better self-development leverage from existing research.

### 12. Add cross-channel profile variance

**Why:** Zera should eventually adapt her presentation by channel while preserving constitution.

**Impact:** More range with a stable core.

## P3 — Later, Only After P0-P2 Stabilize

### 13. Container isolation for sensitive tasks
### 14. Deeper local fallback runtime
### 15. Cross-system role mapping and swarm participation

These remain valuable, but they should follow internal coherence and evaluation maturity first.

## Priority Rule

If a choice appears between:

- adding new external power
- or tightening Zera's internal coherence, evaluation, and memory quality

choose internal coherence first.

That is what allows autonomy and personality growth to scale without collapse.
