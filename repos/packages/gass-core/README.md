# GASS Core (Godot Asset Smart System)

**Phase 0 contracts and deterministic placement planning for Godot 4 assets.**

Follows official Godot 4 project organization best practices + Antigravity workspace standards (snake_case, feature co-location, addons/ for third-party, explicit manifests for reversibility).

## Available in Phase 0
- **Typed contracts** for asset provenance, organization inputs and plans.
- **Deterministic Match-3 planning** through `FolderOrganizer.plan_placement()`.
- **Validation and serialization** for the boundary models.
- **Zero writes**: no downloader, extraction, registry update, importer, writer, or CLI entry point is implemented.

## Non-Goals (MVP)
GUI, full editor plugin, heavy binary processing, C# specifics.

## Installation (dev)
```bash
cd repos/packages/gass-core
python -m pip install -e .
```

## Quick Usage (library only)

The package has no console script in Phase 0. Planning is deterministic and non-mutating:
```bash
decision = organizer.plan_placement(zip_path, asset)
```

## Folder Convention (Smart Match-3)
- Third-party addons/plugins → `addons/<sanitized-slug>-v{version}/` (with plugin.cfg preserved).
- Feature-co-located assets → `assets/`, `entities/<name>/`, `ui/`, `systems/`, `levels/...` (inferred from content + official guidance).
- Raw/ignored → `assets/imported/...` + `.gdignore`.
- All tracked in `.gass/manifest.jsonl` + per-asset `.gass-meta.json` sidecars for full audit/reversibility.

See implementation plan (in repo docs/plans) for exact 3-axis scoring. Applying a
plan is intentionally out of scope until an explicit later phase.

## Development
- TDD mandatory (tests/ first).
- `pytest` (pythonpath=src via pytest.ini).
- Follow 02_TECH_STANDARDS.md (DoD): README, tests, .env.example, lessons in docs/ki/.
- Dry-run parity tests required.

## Status
Phase 0 only. The public surface is typed contracts, schema validation, and
deterministic planning; it makes no filesystem, network, or Godot mutations.

Last updated: 2026-05-30
```

## Structure
See approved implementation plan for full package layout and contracts.
