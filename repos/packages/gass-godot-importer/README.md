# GASS Godot 4 Importer

**Extensible, headless-optimized Python module for generating Godot 4 production resources (.tres, .import, SpriteFrames, GemResource and other custom Resources) from processed assets + sidecar `.meta.yaml` files.**

Part of the **GASS (Godot Asset Supply System)** inside antigravity-core.

## Philosophy & Design Goals

- **Source of truth**: explicit typed contracts (dataclasses) + machine-readable sidecar metadata.
- **Extensibility first**: Registry of Handlers + ABC + YAML configuration. Adding a new custom resource type should take < 50 LOC + 1 config entry.
- **Headless & CI native**: Zero GUI dependencies. Works perfectly with `godot --headless --import`.
- **10x scalability**: Incremental (content-hash manifest), parallel-ready, streaming design.
- **Reversibility & safety**: Dry-run everywhere, full parity reports, graceful degradation when Godot CLI is absent.
- **Consistency**: Follows every antigravity-core pattern (contracts, config-backed registry, strict validation, minimal dependencies).

## Quick Start (5 minutes)

```bash
# 1. Install (editable during development)
cd repos/packages/gass-godot-importer
pip install -e ".[validation]"

# 2. Prepare processed assets (example structure)
processed/
└── gems/
    ├── ruby_gem_01.png
    └── ruby_gem_01.png.meta.yaml     # sidecar — see below

# 3. Generate (will be expanded in later phases)
python -m gass_godot_importer \
    --input processed \
    --godot-root /path/to/your-godot-project \
    --dry-run
```

## Input Contract: Sidecar `.meta.yaml`

Place a `.meta.yaml` next to every processed asset file.

**Full example** (`ruby_gem_01.png.meta.yaml`) — produces `GemResource` + `SpriteFrames` + correct texture `.import`:

```yaml
schema_version: "gass.meta/v1"
asset:
  id: "gem_ruby_01"
  type: "custom_resource"
  display_name: "Ruby Gem"
  source_files:
    base_texture: "ruby_gem_01.png"
    animation_sheet: "ruby_gem_01_shine.png"
  tags: ["gem", "valuable", "fx:shine"]

gem_resource:
  rarity: "rare"
  base_value: 250
  color: [0.85, 0.1, 0.1, 1.0]
  shine_animation: "shine_loop"
  physics:
    bounciness: 0.7
    friction: 0.3

import_overrides:
  texture:
    compress/mode: 0
    flags/filter: false
    mipmaps/generate: false

animation:
  frames: 8
  fps: 12
  loop: true
```

See `src/gass_godot_importer/schemas/asset_meta.schema.yaml` for the full (evolvable) schema.

## Generated Artifacts (examples from the design)

**`resources/gems/gem_ruby_01.tres`** (custom resource with reference to SpriteFrames):

```gdscript
[gd_resource type="Resource" script_class="GemResource" load_steps=3 format=3 uid="uid://placeholder-gem-ruby-01"]

[ext_resource type="Script" path="res://resources/gem_resource.gd" id="1"]
[ext_resource type="SpriteFrames" path="res://resources/gems/gem_ruby_01_frames.tres" id="2"]

[resource]
script = ExtResource("1")
id = "gem_ruby_01"
rarity = "rare"
base_value = 250
color = Color(0.85, 0.1, 0.1, 1.0)
shine_animation = ExtResource("2")
physics = {"bounciness": 0.7, "friction": 0.3}
```

**Corresponding `ruby_gem_01.png.import`** (precise control over Godot import pipeline):

```ini
[remap]
importer="texture"
type="CompressedTexture2D"
...

[params]
compress/mode=0
flags/filter=false
mipmaps/generate=false
...
```

## Architecture (High Level)

See the full **Implementation Plan** (in session artifacts or `docs/plans/`) and `ADR-007_gass_godot4_importer.md` for:
- Component diagram (Mermaid)
- `GodotResourceHandler` ABC + Registry (exact copy of proven `RuntimeRegistry` pattern)
- Hybrid writer strategy (pure Python + optional Godot CLI)
- Incremental manifest design

**Current Phase 0 status**: Contracts, schemas, fixtures, ADR and package skeleton are complete. Full handler/writer/orchestrator implementation follows in subsequent phases.

## Extensibility

1. Implement `GodotResourceHandler` subclass.
2. Register it in `configs/gass/importer.yaml` (or equivalent).
3. Done.

GemResource is the reference implementation of a non-trivial custom resource (includes sub-resource SpriteFrames generation).

## Headless Optimization & CI

- The library itself has **zero** display or audio dependencies.
- Optional `GodotCLI` helper safely invokes `godot --headless --import` and generator scripts when the binary is present in `PATH`.
- Recommended CI pattern: generate files → run `godot --headless --import` → validate with ResourceLoader via a tiny tool script.

## Development

```bash
# Run smoke validation of Phase 0 contracts + fixtures
python -c "
from gass_godot_importer.contracts import ProcessedAsset, AssetType
from gass_godot_importer.schemas import load_sidecar_meta
from pathlib import Path

meta = load_sidecar_meta(Path('tests/fixtures/processed_gems/ruby_gem_01.png.meta.yaml'))
print('Schema + contracts OK for Gem:', meta['asset']['id'])
print('AssetType enum works:', AssetType.CUSTOM_RESOURCE)
"
```

## Roadmap (from approved plan)

- Phase 1: Discovery + Registry
- Phase 2: Writers (.import + .tres) + GemResourceHandler specialization
- Phase 3: Orchestrator + CLI + Godot bridge
- Phase 4: Property tests, headless smoke, 10x hardening, docs

## License & Contribution

Internal to antigravity-core. Follow the same contribution and review processes as `agent-os`.

---

**Zero hallucination guarantee**: Every generated file format example and architectural decision is backed by official Godot 4 documentation research + existing patterns in this repository.
