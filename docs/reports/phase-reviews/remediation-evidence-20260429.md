# Remediation Evidence Freeze (2026-04-29)

## 1. System State
- **Branch**: `fix/stabilization-governance-c4c5-20260429`
- **Head**: `3ed60f5` (chore: clean up repo...)
- **Runner**: `uv run pytest` (verified)
- **Interpreter**: `/Users/user/antigravity-core/repos/packages/agent-os/.venv/bin/python3`
- **Dependencies**: `pytest`, `yaml` verified in `.venv`.

## 2. Test Baseline (Post-Initial Stabilization)
- **Total Tests**: 508
- **Passed**: 481
- **Failed**: 26
- **Errors**: 1
- **Skipped**: 8
- **Total Failure Count**: 27 (Significant improvement from 66)

## 3. Environment Diagnosis
- **Global Python**: 3.14.4 (Homebrew)
- **Project Virtual Env**: Active via `uv`
- **Status**: Stable. False positives from missing dependencies are eliminated.

## 4. Remaining Failure Set (To be Classified)
Top failing tests:
- `TestSwarmctlDoctor::test_doctor_hash_drift_is_warning_by_default`
- `TestSwarmctlDoctor::test_doctor_warn_only_returns_ok`
- `TestSwarmctlDoctor::test_doctor_warns_when_wiki_core_qmd_is_unavailable`
- `TestSwarmctlTraceCoverage::test_agent_runtime_emits_complete_event_sequence`
- `TestSwarmctlTraceCoverage::test_agent_runtime_emits_verification_result`
- `TestZeraTelemetryContracts::test_command_telemetry_schemas_include_runtime_parity_fields`
- `integration/test_router_baseline.py::test_routing` (ERROR)
