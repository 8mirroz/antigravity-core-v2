# 07. Memory and Context Audit

## Current Architecture
- L1: `configs/orchestrator/user_profile.json` -> `ProfileManager` -> injected into `objective`.
- Store: `.agent/memory/memory.jsonl` via `MemoryStore`.
- Declared layering: `configs/global/memory_policy.yaml`, `memory_write_policy.yaml`, `memory_mesh.yaml`, `memory_policy_layer.py`, `memory/layered_retriever.py`.
- Runtime evidence: retrieval and some writes exist, but most writes remain flat JSONL with weak scope discipline.

## Evidence
- `.agent/memory/memory.jsonl` contains thousands of rows dominated by `memory_class=general` and `promotion_state=session_only`.
- Observed distribution is heavily flat: roughly `2498/2691` rows are `memory_class=general`, `2463/2691` are `promotion_state=session_only`, and only `8` entries are explicitly scope-tagged.
- Trace contains 117 `memory_retrieval_scored` events and 221 `goal_stack_updated` events, but lacks rich policy-block / dedup / stale-memory rejection telemetry.

## Contamination Risks
1. L1 profile injection can over-bias every objective regardless of task.
2. Declared layered model is not materially enforced on most writes.
3. Memory metrics in the prompt brief cannot be fully computed from current trace/event set.
4. Runtime fallback to `agent_os_python` bypasses most meaningful memory behavior.

## Documented But Not Actually Enforced
- Curated memory writes.
- Scope-first storage for `session/project/workspace/user_preferences`.
- Strong stale-memory rejection.
- Constraint against unverified emotional overfitting beyond prose-level rules.

## What Can Be Scored Credibly
- Presence/absence of retrieval events.
- Presence/absence of goal-stack updates.
- Approximate ratio of generic vs scoped memory rows.
- Existence of L1 profile injection.

## What Is Currently Impossible To Score Honestly
- Retrieval precision / recall at benchmark quality.
- Compaction loss rate.
- Stale-memory rejection rate.
- Long-context persona retention.
- Contradiction handling quality across resumed sessions.

## Optimization Direction
- Route all runtime writes through `MemoryPolicyLayer` or remove the illusion that this is already true.
- Emit explicit events for scope selection, dedup result, stale-memory rejection, and write-block reasons.
- Separate persona memory facts from generic run-state rows.
