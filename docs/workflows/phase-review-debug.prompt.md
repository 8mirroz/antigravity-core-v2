# Phase-Aware Review & Debug Workflow

## Policy Entry Point
Use these three policy artifacts together as a single operator entry point:
- `configs/review/risk-scoring.yaml` (risk score and escalation thresholds)
- `configs/review/stage-gates.yaml` (required gates by stage and change type)
- `configs/tooling/selective_test_engine.yaml` (cheap + targeted + expensive-by-risk test selection)

## Input
- `project_phase`
- `changed_files`
- `diff_size`
- `affected_domains`
- `test_history`
- `risk_score`
- `previous_findings`

## Daily Flow
1. Estimate risk with `configs/review/risk-scoring.yaml`.
2. Resolve required gates from `configs/review/stage-gates.yaml`.
3. Select minimal deterministic checks from `configs/tooling/selective_test_engine.yaml`.
   - Planner command: `make selective-test-plan DIFF=config,mcp RISK=35`
4. Run mandatory pre-merge migration check:
   - `make p0-verify-core`
   - Pass criterion: `matched_rename_candidates == 0` (`status=no_ambiguity_detected`, exit code `0`).
5. Run selected tests and emit findings.

## Algorithm
1. Classify project stage (`S0..S4`).
2. Classify change type.
3. Estimate blast radius.
4. Select review depth (`medium|high|deep`).
5. Select minimum sufficient tests.
6. Run required gates.
7. Emit prioritized findings (`P0/P1/P2`).
8. Propose patch plan with rollback.
9. Re-run only affected gates.
10. Produce final report.

## What To Run By Diff Type
| Diff type | Required deterministic checks |
| --- | --- |
| `config_policy` | `make p0-verify-core` |
| `mcp_profile` | `make p0-verify-core` |
| `routing_core` | `pytest -q repos/packages/agent-os/tests/test_routing_vector.py repos/packages/agent-os/tests/test_workflow_router.py` |
| `tests_only` | `make p0-verify-deterministic` |
| `docs_migration` | `make p0-verify-core` |

## Report Template
- Summary
- Diff baseline
- Risk score + rationale
- Tests run + results
- Findings (P0/P1/P2)
- Patch plan
- Deferred risks
- Rollback path

## Guardrails
- Do not run full regression for low-risk docs-only diffs.
- Escalate to deep review when risk >= 70.
- Run forensics only if bug is not reproducible or recurrence pattern is unclear.
- Enable release gate only for staging/production targets.
- Keep non-blocking warnings explicit: `non-blocking`, `owner`, `next task`.
