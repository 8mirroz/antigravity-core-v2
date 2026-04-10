# 16. System Evolution Plan

## Cadence
- Full system audit: monthly or after any C4-C5 control-plane change.
- Benchmark rerun: after routing/provider/benchmark analyzer changes.
- Persona regression run: after any persona, eval, mode-router, or memory-policy change.
- Adapter parity check: after Hermes/Gemini profile sync changes.

## Regression Requirements
- No change to runtime provider config without provider-registration test.
- No change to benchmark analyzer without case-identity regression tests.
- No change to persona or memory governance without eval-harness update.
- No workflow catalog change without existence validation for assets.

## Storage Policy
- All future full-system audits live under `docs/audits/agents/hermes-zera/<date>__full-system-audit/`.
- Historical benchmark artifacts remain evidence-only unless regenerated under a validated analyzer.
- Home-profile drift snapshots should be captured into audit artifacts, not scattered repo docs.

## Rollback Discipline
- Every governance-affecting change must declare rollback path before promotion.
- Benchmark analyzer changes require before/after replay on the same canonical case set.
- Persona calibration changes require rollback to prior persona pack version on boundary regressions.
