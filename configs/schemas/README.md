# Legacy Schemas Layer

Status: legacy compatibility layer.

Canonical schemas live in `configs/registry/schemas/`.
Use this folder only for backward compatibility and migration support.

Migration policy:
- New schema updates go to `configs/registry/schemas/` first.
- Legacy copies may be kept temporarily if required by older tooling.
- Remove legacy duplicates after downstream consumers migrate.
