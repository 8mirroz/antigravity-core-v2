---
description: Polyglot auto-optimization routing for multi-language, multi-model execution with cross-agent handoffs and self-improving memory
---

# Polyglot AutoEvo Routing Workflow (Global Capability Layer)

**Goal:** добавить в глобальную систему слой polyglot-orchestration, который:
- выбирает лучший язык/стек/принцип под тип подзадачи,
- копирует/адаптирует лучшие найденные решения из исследований,
- передает handoff-пакеты между специализированными агентами,
- ускоряет delivery через mid-tier orchestrator + free worker swarm,
- улучшает маршрутизацию на основе trace/metrics/memory.

## Activation
Use this workflow when at least one condition is true:
- explicit mode `/polyglot`
- task requires multiple programming languages or runtimes
- user asks for "best proven solution" from research and adaptation
- C3+ with clear lane separation (UI/backend/automation/data)
- speed target favors parallel specialized execution

## Inputs (mandatory)
- User task + constraints
- `.agent/config/workflow_sets.active.json`
- `configs/tooling/polyglot_execution_matrix.json`
- `configs/tooling/polyglot_handoff_contract.json`
- `.agent/workflows/task-blueprint-selection.md`
- `.agent/workflows/multi-agent-routing-v3-free-first.md` (if `/neo` or architecture-heavy)
- `.agent/memory/build-library/indexes/best_library_snapshot.json`
- `.agent/memory/repos-catalog/indexes/repos_index.json`
- `.agent/memory/repos-catalog/indexes/navigation_shortcuts.json`

## Output (required)
1. `Polyglot Council Packet` (EN system fields + RU summary)
2. `Lane Plan` (primary/fallback languages + principles + roles)
3. `Handoff Packets` (one per lane transition using contract)
4. `Execution Sequence` (ordered steps with checkpoints)
5. `Optimization Capture Plan` (what to save into build-memory/KI/patterns)

## Phase 1. Normalize Problem (Language-Agnostic Kernel)
1. Extract the algorithmic core (`algorithm_kernel`):
   - input/output contracts
   - invariants
   - failure modes
   - latency/cost constraints
2. Split task into lane candidates (examples):
   - `UI/web` lane
   - `backend/API` lane
   - `automation/glue` lane
   - `data/research` lane
   - `perf/core` lane
3. Decide if polyglot is truly needed:
   - if single-stack path dominates on speed+stability, fallback to `task-blueprint-selection`

## Phase 2. Generate Candidate Lanes (Language + Principle)
Use `configs/tooling/polyglot_execution_matrix.json`.

For each subtask, generate `2-3` candidates:
- language lane (`py-svc`, `ts-ui`, `go-conc`, `rs-core`, `sh-glue`)
- engineering principle (`imp-fast`, `mod-contract`, `evt-pipe`, `df-bench`)
- role allocation (`AJ`, `MO`, `FW`, `RG`)

Compute lane score (0-100):
- `task_fit`
- `speed`
- `free_coverage`
- `stability`
- `reusability`
- `integration_simplicity`
- apply bonuses/penalties from matrix

## Phase 3. Research Copy / Adapt (Copy-Adapt-Verify)
Goal: reuse best known solutions **without blind copying**.

Required protocol:
1. Load best internal evidence first:
   - `build-memory` (validated/gold)
   - `docs/ki`, `docs/patterns`
   - `repo-catalog` aliases
2. Add external research references (when available in local docs/reports).
3. For every copied pattern, capture:
   - source URL/path + ref (commit/tag/date if known)
   - license review state
   - adaptation notes
4. Never copy secrets or large proprietary code blocks.
5. Require verification or benchmark target before promotion.

## Phase 4. Council Decision (Architecture Reasonableness)
1. `Architect Judge` compares lane candidates and selects:
   - `primary lane map`
   - `fallback lane map`
   - `handoff boundaries`
2. `Mid Orchestrator` creates execution order:
   - parallelizable lanes first
   - contract-producing lanes before dependent lanes
   - review gates before merge/handoff
3. If uncertainty remains high, use `/neo` + bounded Ralph loop (`best-of-N`) for architecture options.

## Phase 5. Handoff Contract Generation
For every agent-to-agent transfer (especially cross-language), emit a packet matching:
- `configs/tooling/polyglot_handoff_contract.json`

Minimum handoff payload:
- problem kernel
- selected lane + principle
- source patterns and adaptation notes
- deliverables + acceptance
- benchmarks + budgets
- next agent action

## Phase 6. Execution Orchestration (Fast + Free)
Default pattern:
- `MO` (mid-tier orchestrator) controls sequence/checkpoints
- `FW` workers implement lane tasks in parallel where safe
- `RG` reviewer validates cross-language interfaces

Recommended bounded Ralph loop policy:
- `C1-C2`: disabled
- `C3`: optional `2-3`
- `C4-C5`: bounded `3-5` on architecture-risk lanes only

## Phase 7. Self-Optimization & Memory Promotion
After completion (or major checkpoint), capture:
- `trace events` -> `configs/tooling/trace_schema.json`
- metrics (`pass/tool_success/flake/latency`) -> metrics dashboard
- successful lane combinations -> Build Memory Library (`candidate`/`validated`)
- reusable contracts/patterns -> `docs/patterns`
- routing improvements -> diff-spec proposal (do not auto-apply)

## Output Template (compact)
```json
{
  "mode": "/polyglot",
  "kernel": {"problem": "...", "invariants": [], "failure_modes": []},
  "lanes": [
    {"subtask": "ui", "lane": "ts-ui", "principle": "mod-contract", "role": "FW", "score": 87},
    {"subtask": "api", "lane": "py-svc", "principle": "evt-pipe", "role": "FW", "score": 84}
  ],
  "orchestrator": {"role": "MO", "tier": "quality"},
  "judge": {"role": "AJ", "tier": "reasoning_or_quality"},
  "handoffs": [{"from": "api", "to": "ui", "contract": "polyglot_handoff_contract"}],
  "sequence": ["repo-memory-refresh", "triage", "task-blueprint-selection", "polyglot-autoevo-routing", "swarm-review"],
  "capture": ["self-learning-retro", "build-memory-capture"]
}
```
