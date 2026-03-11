# Implementation Plan - Benchmark V3

Raise the benchmark system from report generation to an operational control plane with CI gating, regression detection, and slice-aware dashboards.

## User Review Required
None for the current phase. The next phase should confirm threshold ownership for CI gate failures.

## Proposed Changes

### Step 1: CI Gate

#### Add strict threshold evaluation [configs/tooling/analyze_benchmark.py]
- [ ] Add CLI flags for `--strict` and threshold overrides sourced from config.
- [ ] Fail the process when score, pass rate, P95, or report confidence violate thresholds.
- [ ] Emit machine-readable gate results into `docs/ki/benchmark_gate.json`.
- [ ] Verification: run a fixture-backed test that exits non-zero on degraded metrics.

#### Wire gate into workspace automation [Makefile]
- [ ] Add `benchmark-gate` target that runs `swarmctl benchmark` and then strict analysis.
- [ ] Keep `benchmark-report` non-blocking for local analysis.
- [ ] Verification: run the target against a fixture trace and confirm exit code behavior.

### Step 2: Regression Detection

#### Compare against recent history [configs/tooling/analyze_benchmark.py]
- [ ] Add drop-detection rules for score, pass rate, escalation rate, and P95.
- [ ] Write `benchmark_regressions.json` with current deltas and triggered rules.
- [ ] Tag severe regressions separately from expected suite variance.
- [ ] Verification: add tests for delta-based alerts using synthetic history.

#### Add stable alert contract [configs/tooling/benchmark_config.json]
- [ ] Move regression thresholds into config so CI and dashboards share one source of truth.
- [ ] Define severity mapping for warn vs fail states.
- [ ] Verification: snapshot-test parsed alert configuration.

### Step 3: Dashboard Slices

#### Materialize analytical dimensions [configs/tooling/analyze_benchmark.py]
- [ ] Aggregate history by model, orchestration path, task type, and complexity.
- [ ] Output `benchmark_slices.json` for dashboard consumers.
- [ ] Preserve compatibility with existing `metrics_dashboard_template.json` consumers.
- [ ] Verification: add a test that validates per-model and per-task slice rollups.

#### Expose dashboard-ready artifacts [configs/tooling/metrics_dashboard_template.json]
- [ ] Map new JSON artifacts into dashboard panels for latest score, regressions, and slices.
- [ ] Keep Markdown as the human-readable audit surface.
- [ ] Verification: render a sample dashboard config from fixture data.

## Verification Plan
### Automated Tests
- `pytest -q repos/packages/agent-os/tests/test_analyze_benchmark.py`
- `pytest -q repos/packages/agent-os/tests/test_swarmctl_benchmark.py`

### Manual Verification
1. Run `make benchmark-report` after a real `swarmctl benchmark` execution.
2. Inspect `docs/ki/benchmark_latest.json` and `docs/ki/benchmark_anomalies.json` for case coverage and taxonomy.
3. Confirm the latest Markdown report matches the JSON metrics and trend deltas.
