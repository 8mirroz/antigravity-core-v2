# Antigravity Core

Runtime-first control plane for multi-agent execution, validation, and governance.

## Operating Contract

- `configs/`, `repos/`, `runtime/`, `tests/`, `genesis/` are the active core graph.
- external surfaces are tracked explicitly through `.gitmodules` and `configs/governance/repo_inventory_manifest.yaml`.
- `sandbox/` is non-canonical by default.
- `archive/` stores historical evidence and legacy residue outside release truth.

## Canonical Commands

```bash
make doctor
make verify-core
make verify-release
make repo-doctor
make inventory
```

## Lifecycle Classes

- `core`: executable control-plane code, contracts, configs, tests, required docs
- `external`: imported or mirrored dependencies with explicit update policy
- `sandbox`: experimental/reference-only surfaces excluded from core release gates
- `archive`: historical evidence, migration residue, and legacy reports

## Active Truth Surfaces

- Runtime health: `make doctor`
- Core verification: `make verify-core`
- Release readiness: `make verify-release`
- Inventory artifact: `reports/repo-inventory/latest.json`
- Compatibility snapshot: `docs/reports/repo_state_snapshot.json`

## Where To Work

- Production/runtime changes: `repos/`, `runtime/`, `configs/`
- Governance and docs parity: `genesis/`, `docs/`, `configs/governance/`
- Prototypes and imported reference material: never treat `sandbox/` as release canon
