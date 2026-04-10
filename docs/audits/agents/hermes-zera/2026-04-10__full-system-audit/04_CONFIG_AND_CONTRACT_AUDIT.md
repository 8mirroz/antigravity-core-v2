# 04. Config and Contract Audit

## Highest-Severity Mismatches
1. **`runtime_providers.json` declares `mlx_lm` as enabled, but `RuntimeRegistry` has no factory for it.**
   - Symptom: provider can be “selected” in config space but is unreachable in code.
   - Evidence: `configs/tooling/runtime_providers.json`, `repos/packages/agent-os/src/agent_os/runtime_registry.py`.
2. **`zera_command_registry.yaml.telemetry_schema.required_fields` is non-binding.**
   - Symptom: emitted `zera_command_resolved` events miss fields that config declares required.
   - Evidence: `configs/tooling/zera_command_registry.yaml`, `scripts/zera_command_runtime.py`, `logs/agent_traces.jsonl`.
3. **`mcp_profiles.json` validation contract is false-positive.**
   - Symptom: `scripts/test_mcp_profiles.py` exits `0` and prints “All tests passed (7/8)” despite routing mismatch.
   - Evidence: `scripts/test_mcp_profiles.py`, observed stdout.
4. **Workflow set contract points to absent assets.**
   - Symptom: `.agent/config/workflow_sets.active.json` and `workflow_sets_catalog.json` reference missing `.agent/workflows/*.md`.
   - Evidence: `.agent/workflows` is empty.

## Contradictory Defaults
- `runtime_providers.json` says `mlx_lm.enabled=true`; code effectively says “unavailable.”
- `zera_client_profiles.yaml` says Gemini is a normal client; `scripts/zera_command_runtime.py` says Gemini execution is render-only.
- `background_jobs.yaml` governs repo-side jobs, but `~/.hermes/profiles/zera/cron/jobs.json` adds an extra self-evolution sidecar outside repo policy.
- `benchmark_gate` passes while benchmark anomalies report full missing canonical case set.

## Unconsumed Keys
- `runtime_providers.json.providers.*.supported_task_types`
- `runtime_providers.json.providers.*.supported_channels`
- `zeroclaw_profiles.json.profiles.*.channel`
- `zeroclaw_profiles.json.profiles.*.memory_policy`
- `zeroclaw_profiles.json.profiles.*.workspace_scope`
- `zeroclaw_profiles.json.profiles.*.tool_allowlist`
- `zera_client_profiles.yaml.repo_semantics`
- `zera_client_profiles.yaml.secret_policy`
- `zera_client_profiles.yaml.parity_requirements`
- Large parts of `prompt_assembly.yaml`

## Path and Platform Brittleness
- Hermes profile `terminal.cwd` is `.` instead of an absolute repo path.
- `scripts/hermes-sync-config.sh` hardcodes `/Users/user/antigravity-core`.
- `scripts/test_mcp_profiles.py` hardcodes absolute repo paths and uses a local notion of “known servers.”
- Home-profile cron jobs create active behavior outside repo-tracked configs.

## Safe-Fix Candidates
- Add config-vs-code provider registration test for every enabled provider.
- Make MCP profile validator fail non-zero on any routing mismatch.
- Add workflow existence validator for `.agent/workflows/*`.
- Validate command telemetry against registry-required fields at emission time.
- Add home-profile parity doctor for Hermes/Gemini/Zera cron.
