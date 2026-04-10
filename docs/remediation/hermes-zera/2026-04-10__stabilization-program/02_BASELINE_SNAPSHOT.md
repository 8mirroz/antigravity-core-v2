# Baseline Snapshot

## Baseline Date
- 2026-04-10

## Current Truth Before Remediation
- `scripts/test_mcp_profiles.py` reports success despite `7/8` routing checks.
- `configs/tooling/analyze_benchmark.py` treats repeated `::rN` and `real-trace-*` variants as coverage, while canonical expected-case matching fails.
- `RuntimeRegistry` does not register `mlx_lm`, despite `configs/tooling/runtime_providers.json` declaring it enabled.
- `.agent/workflows/` is empty while `.agent/config/workflow_sets.active.json` and `configs/tooling/workflow_sets_catalog.json` claim active workflow assets.
- `logs/agent_traces.jsonl` contains `persona_eval_scored` only for `mode=plan` in the measured sample.
- `.agent/memory/memory.jsonl` is dominated by flat `general` / `session_only` records.

## Baseline Metrics Source
- See `artifacts/baseline_metrics.json` for the measured and inferred baseline values used for remediation diffs.

