# 13. Root Cause Analysis

## RC-1. Declarative surface area exceeds executable enforcement
- Symptom: configs and docs promise more than runtime actually does.
- Root cause: large policy/config corpus was added faster than code consumers and validators.
- Affected nodes: `configs/tooling/*`, `configs/personas/zera/*`, `RuntimeRegistry`, `persona_eval.py`, workflow catalogs.
- Severity: critical.
- User impact: misleading operator confidence and false maturity signals.
- Recommended fix: reduce or validate every declarative surface against live consumers.

## RC-2. Success signals are emitted too early and too optimistically
- Symptom: selected provider and verification appear healthy even when execution is missing or degraded.
- Root cause: telemetry semantics conflate “selected”, “completed”, and “verified”.
- Affected nodes: `agent_runtime.py`, `agent_os_python.py`, `observability.py`, benchmark analyzer.
- Severity: high.
- Recommended fix: split runtime lifecycle states and hard-fail unverifiable completion.

## RC-3. Benchmark analyzer lacks identity normalization and anomaly penalties
- Symptom: gate passes with contradictory suite diagnostics.
- Root cause: raw `case_id` comparison plus total-case coverage arithmetic.
- Affected nodes: `analyze_benchmark.py`, `benchmark_latest.*`.
- Severity: critical.
- Recommended fix: normalize canonical case IDs, separate repeats/sample cases, and fail on missing canonical IDs.

## RC-4. Repo policy and operator-side active state are not reconciled continuously
- Symptom: Hermes/Gemini parity drift and extra cron sidecars.
- Root cause: sync scripts are advisory; no blocking parity doctor.
- Affected nodes: `scripts/hermes-sync-config.sh`, home profile files.
- Severity: medium.
- Recommended fix: add blocking parity healthcheck and canonical export/import discipline.
