# 15. Quick Wins

1. Make `scripts/test_mcp_profiles.py` exit non-zero on failed routing tests.
2. Add `test_enabled_runtime_providers_are_registered`.
3. Add `test_workflow_catalog_paths_exist`.
4. Add `test_benchmark_gate_fails_when_expected_cases_missing`.
5. Change `agent_os_python` verification event from `status=ok` to `status=not-run` or `warn`.
6. Normalize benchmark case IDs by stripping `::rN` for canonical matching.
7. Flag `real-trace-*` cases as non-canonical sample inputs excluded from coverage.
8. Add doctor warning when `~/.hermes/profiles/antigravity/config.yaml` uses `terminal.cwd: .`.
9. Quarantine or document `~/.hermes/profiles/zera/cron/jobs.json`.
