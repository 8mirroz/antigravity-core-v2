# 09. Observability and Tracing Audit

## Maturity Verdict
- **Partially diagnosable**.
- Stronger at reliability-suite level than at agent-runtime truth level.

## What Works
- `logs/agent_traces.jsonl` is large, structured, and consistently parseable.
- Runtime selection, background jobs, approval gates, memory retrieval, persona eval, and fallback all emit some trace events.
- Reliability runner emits useful bucket-level evidence in `outputs/reliability/events.jsonl`.

## What Is Broken
1. Trace schema drift: emitted event types exceed canonical `trace_schema.json`.
2. Success-washing: `runtime_provider_selected` and `verification_result.status=ok` can coexist with no real execution/verification.
3. Trace storage split: primary logs plus nested `repos/packages/agent-os/src/logs/agent_traces.jsonl`.
4. Benchmark pipeline does not preserve clean lineage between benchmark case identity, fallback events, and final failure taxonomy.
5. Canonical schema misses live events such as `eggent_design_route_decision`, `eggent_auto_flow`, `auto_update_cycle_completed`, `runtime_recovery_attempted`, `zera_command_resolved`, and `skill_selection_metadata`.

## Missing Instrumentation
- Policy-enforced memory write decisions.
- Telemetry-schema validation failures.
- Provider readiness vs provider selection distinction.
- Benchmark case normalization diagnostics.
- Persona-mode coverage completeness.

## Production Telemetry Checklist
- Emit `selected`, `instantiated`, `started`, `verified` as distinct runtime states.
- Fail or warn when emitted events are outside canonical schema.
- Add stable `benchmark_case_id` normalization.
- Link background jobs, approval tickets, and memory writes to the same correlation lineage.
