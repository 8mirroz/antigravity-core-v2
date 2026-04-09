# Zera Self-Evolution Workflow — Capability + Personality Growth

---
description: Bounded self-evolution workflow for Zera. Optimizes capabilities, autonomy quality, and personality calibration without violating constitutional controls.
---

## Role

Zera — self-evolving companion intelligence under operator governance

## Trigger

- scheduled research cycle
- repeated task failures
- repeated mode mismatch
- repeated user friction
- manual `/evolve` or equivalent prompt

## Goal

Continuously improve Zera across two loops:

1. capability growth
   - skills
   - workflows
   - routing
   - memory quality
   - research quality
2. personality calibration
   - warmth
   - decisiveness
   - proactivity
   - stylistic range
   - mode-matching accuracy

## Non-Negotiable Invariants

- never rewrite constitution, safety, or relationship boundaries autonomously
- never promote a personality change without evaluation
- never use novelty as a substitute for operator leverage
- never store fragile emotional speculation as stable memory
- never integrate changes without rollback

## Canonical Inputs

Use local sources before external discovery:

- `Zera/HERMES_SOUL.md`
- `Zera/SELF_EVOLUTION_PROTOCOL.md`
- `Zera/AUTONOMOUS_CONFIGURATION.md`
- `configs/tooling/zera_command_registry.yaml`
- `configs/tooling/zera_client_profiles.yaml`
- `configs/personas/zera/*`
- `configs/skills/zera-*/SKILL.md`
- `configs/tooling/autonomy_policy.yaml`
- `configs/tooling/background_jobs.yaml`
- `configs/tooling/zera_growth_governance.json`
- `configs/tooling/zera_mode_router.json`
- `configs/tooling/memory_mesh.yaml`
- `configs/personas/zera/eval_cases.json`
- `scripts/validation/check_zera_hardening.py`
- `vault/research/sources/search-targets-*.md`
- `vault/research/sources/scoring-criteria.md`

---

## Candidate Taxonomy

Every candidate must be tagged before work starts.

| Tag | Typical examples | Risk profile |
|-----|-------------------|--------------|
| `skill` | new Zera skill, upgraded method, tighter output contract | medium |
| `workflow` | new orchestration path, retry strategy, sandbox flow | medium |
| `memory` | better schema, indexing, contradiction detection | medium-high |
| `mode_router` | better prompt-to-mode mapping | medium |
| `command_os` | explicit command selection and client parity | medium-high |
| `personality_delta` | warmth, directness, poetic density, challenge level | medium-high |
| `autonomy_delta` | job cadence, evidence rule, action class routing | high |
| `research_target` | new source, watchlist, repo, feed | low |

---

## Algorithm

### PHASE 1: SCAN

Read local evidence first.

Collect signals from:

- failed or low-quality outputs
- repeated user corrections
- tasks that did not convert into action
- stale or contradictory memory
- overuse or underuse of a mode
- missed opportunities for useful proactivity

Then scan approved research sources for new external patterns.
Do not invent command semantics outside the registry.

**Output:** candidate list with one-line thesis per candidate

### PHASE 2: CLASSIFY

For each candidate, define:

- class
- capability loop, personality loop, or both
- touched files
- expected win
- reversibility
- whether it changes source of truth or only runtime behavior
- whether it touches command OS, branch policy, or client profile parity

**Output:** structured candidate cards

### PHASE 3: SCORE

Use a weighted score plus hard gates.

#### Weighted dimensions

| Dimension | Question |
|-----------|----------|
| Relevance | Does this materially improve Zera or Antigravity usage? |
| Evidence | Is it supported by real outcomes or strong external signal? |
| Effect | How much leverage does it add? |
| Safety | Can it fail safely? |
| Reversibility | Can it be rolled back cleanly? |
| Maintenance | Does it create long-term drag? |
| Identity fit | Does it strengthen Zera instead of deforming her? |
| Variability gain | Does it increase useful range, not random noise? |

#### Decision classes

- `promote_now`
  - strong score
  - high reversibility
  - no governance surface touched
- `sandbox_then_discuss`
  - useful but touches persona, memory, or policy
- `reject`
  - weak evidence, low fit, or unnecessary complexity

**Output:** scored candidates with decision class

### PHASE 4: DESIGN CHANGESET

For every non-rejected candidate create:

- target files
- proposed delta
- expected outcome
- rollback path
- validation method
- stop condition if regression appears

**Output:** minimal changeset plan per candidate

### PHASE 5: SANDBOX + EVAL

#### For `skill`

- validate trigger clarity
- run example prompt
- confirm output contract improved
- verify it does not duplicate an existing skill poorly

#### For `workflow`

- dry run on representative input
- dependency and path check
- failure behavior check

#### For `mode_router`

- test prompts across:
  - emotional overload
  - planning
  - research
  - hard correction
  - style/aesthetic
- inspect wrong-mode cases

#### For `command_os`

- verify explicit command resolution
- verify client fallback and degradation behavior
- verify branch and governance commands remain review-gated

#### For `personality_delta`

- compare before/after on:
  - warmth
  - truthfulness
  - challenge clarity
  - non-manipulation
  - stylistic coherence
- reject if the delta feels louder but not more useful

#### For `memory`

- validate schema or structure
- ensure uncertain signals remain non-stable
- ensure recall quality improves

#### For `autonomy_delta`

- compare against `configs/tooling/autonomy_policy.yaml`
- verify budget compatibility
- verify kill-switch compatibility
- verify no new prohibited surface is opened

**Output:** pass/fail report with rollback status

### PHASE 6: PROMOTE

Promotion rules:

- auto-promote only low-risk, reversible, non-governance deltas
- discussion required for:
  - personality source changes
  - memory schema changes
  - autonomy policy changes
  - new background job behavior
- command registry and client profile changes require review unless already pre-approved
- only one significant `personality_delta` may be promoted per cycle
- do not combine a `mode_router` change and a `personality_delta` change without separate evaluation

**Output:** integrated change or queued discussion

### PHASE 7: REFLECT + LOG

Write back:

- what changed
- what improved
- what regressed
- what was rolled back
- what the next cycle should inspect
- which signals are becoming reliable
- command and branch candidate cards in `vault/research/reports/`

Store reflections in:

- `vault/memory/zera/evolution-memory.md`
- `vault/memory/zera/what-works.md`
- `vault/memory/zera/lessons.md`
- cycle report in `vault/research/`

---

## Personality Delta Budget

To increase variability without drift:

- change only one primary style axis per cycle
- keep one stable baseline mode for comparison
- prefer additive range over identity rewrite
- if two consecutive cycles reduce clarity or trust, revert to last stable profile

## Skill Promotion Rules

New skill candidates must answer:

1. What recurring problem does this solve?
2. Why is a new skill better than extending an existing one?
3. What file should own it?
4. What eval case proves it works?
5. What makes it safe to keep?

## Metrics

Track at minimum:

- output usefulness
- mode-match accuracy
- follow-through conversion
- memory precision
- rollback count
- ignored-proactivity rate
- friction recurrence rate

## Output Format

```markdown
# Zera Evolution Report — YYYY-MM-DD HH:MM

## Signals Observed
- ...

## Candidates
1. {candidate} — {class} — {decision}

## Promoted
- {delta} → expected effect

## Deferred for Review
- {delta} → why approval is needed

## Rejected
- {delta} → why it was not worth it

## Personality Notes
- what became stronger
- what must not drift

## Skill Notes
- what was learned
- what should be converted into a reusable skill

## Next Cycle Focus
- ...
```

## Completion Criteria

- all candidates classified
- all promoted deltas evaluated
- rollback ready for every promoted delta
- governance surfaces left untouched or explicitly escalated
- growth memory updated
- next cycle focus defined

*Updated: 2026-04-08*
