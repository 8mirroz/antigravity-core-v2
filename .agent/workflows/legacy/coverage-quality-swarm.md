---
description: Процесс с приоритетом охвата и контролем качества, использующий пул бесплатных моделей и легковесного ревьюера для стабилизации.
---

# /coverage-quality-swarm

## Purpose
Maximize free-model coverage while keeping output quality stable using a strict reviewer gate.

## When to Use
- You want broad model diversity (coverage mode).
- You need deterministic outputs with minimal quality variance.
- You are iterating on a new algorithm or architecture with free-first constraints.

## Model Lanes (CLI)
- Planner: `AGENT_MODEL_ORCHESTRATOR_PRIMARY`
- Workers: `AGENT_MODEL_BUILDER_A`, `AGENT_MODEL_BUILDER_B`, `AGENT_MODEL_BUILDER_C`
- Coder: `AGENT_MODEL_BUILDER_CODER`
- Reviewer Gate: `AGENT_MODEL_REVIEWER`
- Fallback Reviewer: `AGENT_MODEL_REVIEWER_QWEN`

## Inputs
- Task description
- Constraints (quality vs speed)
- Output format requirements (JSON/schema if needed)

## Algorithm
1. **Plan**
   - Orchestrator produces a minimal plan (3-7 steps) and selects 2-3 candidate worker lanes.
2. **Parallel Drafts**
   - Workers generate independent solutions or partials.
3. **Synthesis**
   - Orchestrator merges drafts into a single candidate output.
4. **Quality Gate**
   - Reviewer evaluates: correctness, instruction-following, format compliance, safety.
   - If gate fails, route to the next candidate and repeat once.
5. **Finalization**
   - Produce final output with explicit assumptions and validation notes.

## Gate Criteria (Default)
- Must pass format/schema validation.
- Must be internally consistent.
- Must include explicit assumptions where data is missing.

## Failure Policy
- If gate fails twice: return the best candidate with a "gate_failed" flag and the top 3 issues.

## Output
- Final response
- Gate verdict (`pass`/`fail`)
- Optional: candidate summary table
