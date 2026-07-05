# GASS Core (Godot Asset Smart System)

**Production core library for downloading, smart organizing, versioning, deduplicating and tagging Godot 4 assets.**

Follows official Godot 4 project organization best practices + Antigravity workspace standards (snake_case, feature co-location, addons/ for third-party, explicit manifests for reversibility).

## Key Features (MVP)
- **Downloader**: Pluggable sources (Godot Asset Library primary via public API + GitHub + direct). Streaming, hash verification.
- **Smart Match-3 Folder Organizer**: 3-axis heuristic (type/category, zip content signature analysis, Godot compat + source trust tier) to decide canonical placement (addons/<slug>-vX/, assets/..., entities/... per official + community guidance).
- **Versioning + Deduplication**: Content SHA-256 (file + tree) + manifest. Multiple versions coexist. Duplicate detection before any write.
- **Source Tagging**: Full provenance + tier (A/B/C from source_trust patterns). Sidecar metadata.
- **Registry Integration**: Local append-only manifest (JSONL/JSON, modeled on wiki_core + active_set_lib). Optional bridge to main AssetRegistry.
- **Dry-Run Everywhere**: Zero-mutation preview of exact FS decisions, conflicts, sizes. Mandatory for safety.
- **Safety**: Path-traversal resistant zip extract, size caps, input validation, structured errors with codes.
- **Production**: Python 3.12+, full type hints, dataclasses contracts (versioned), unittest/pytest, minimal deps (PyYAML + stdlib).

## Non-Goals (MVP)
GUI, full editor plugin, heavy binary processing, C# specifics.

## Installation (dev)
```bash
cd repos/packages/gass-core
python -m pip install -e .
```

## Quick Usage (CLI + Library)
See `python -m gass_core.cli --help` (after Phase 2+).

All mutating ops support `--dry-run`.

Example (future):
```bash
python -m gass_core.cli download 1234 --dry-run
python -m gass_core.cli organize --dry-run
```

## Folder Convention (Smart Match-3)
- Third-party addons/plugins → `addons/<sanitized-slug>-v{version}/` (with plugin.cfg preserved).
- Feature-co-located assets → `assets/`, `entities/<name>/`, `ui/`, `systems/`, `levels/...` (inferred from content + official guidance).
- Raw/ignored → `assets/imported/...` + `.gdignore`.
- All tracked in `.gass/manifest.jsonl` + per-asset `.gass-meta.json` sidecars for full audit/reversibility.

See implementation plan (in repo docs/plans) for exact 3-axis scoring.

## Development
- TDD mandatory (tests/ first).
- `pytest` (pythonpath=src via pytest.ini).
- Follow 02_TECH_STANDARDS.md (DoD): README, tests, .env.example, lessons in docs/ki/.
- Dry-run parity tests required.

## Status
Early MVP (Phase 1 foundations in progress). See plan for gates and phases.

**Reversibility guaranteed via manifests + dry-run.**

Last updated: 2026-05-30
```

## Structure
See approved implementation plan for full package layout and contracts.
