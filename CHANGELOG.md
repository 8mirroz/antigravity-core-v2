# CHANGELOG

## [Unreleased]
### Added
- **Global Config Validator**: Added `validate_global_configs.py` to enforce rigid structural limits (`auth_strategy`, `rate_limit`, `on_failure`) inside the configuration boundary before load.
- **Config Unit Tests**: Setup baseline configuration contract tests under `tests/config_contracts/`.
- **Telemetry Module**: Created `scripts/tracing_collector.py` to enforce SLO values and thresholds tracking workflow latencies and API limits dynamically.
- **Adaptive Resilience Engine**: Embedded `scripts/adaptive_router.py` measuring failures via the collector to hot-swap configuration profiles (degradation routing).
- **Zera Runtime Integration**: Upgraded `scripts/zera_command_runtime.py` injecting execution latencies straight into the new tracing collector pipeline.

### Changed
- Promoted all fallback logic inside `configs/global/region_profiles.yaml` to `aggressive_auto`, retiring outdated `manual` modes that drove unmitigated terminal crashes.
- Converted L1 configs from narrative states into fully strictly-typed runtime schemas.

### Removed
- Removed generic unhandled fail execution paths mapped in legacy agents; all routing now uses strict memory-aware validation bounds.
