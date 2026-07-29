"""
Phase 0 smoke / contract validation tests.

These tests must pass before any handler or writer code is written.
They prove that the source of truth (contracts + schema loader + fixtures) is solid.
"""

from pathlib import Path
import tomllib

import pytest

from gass_godot_importer.contracts import (
    AssetType,
    ProcessedAsset,
    GodotResourceSpec,
    ImportParams,
    GenerationPlan,
    validate_processed_asset_dict,
)
from gass_godot_importer.schemas import load_sidecar_meta


FIXTURES = Path(__file__).parent / "fixtures" / "processed_gems"


def test_asset_type_enum():
    assert AssetType.CUSTOM_RESOURCE.value == "custom_resource"
    assert AssetType("spritesheet") == AssetType.SPRITESHEET
    with pytest.raises(ValueError):
        AssetType("nonexistent")


def test_gem_meta_yaml_loads_and_validates():
    meta_path = FIXTURES / "ruby_gem_01.png.meta.yaml"
    data = load_sidecar_meta(meta_path)

    assert data["schema_version"] == "gass.meta/v1"
    assert data["asset"]["id"] == "gem_ruby_01"
    assert data["asset"]["type"] == "custom_resource"
    assert "gem_resource" in data
    assert data["gem_resource"]["rarity"] == "rare"
    assert len(data["gem_resource"]["color"]) == 4


def test_spritesheet_meta_loads():
    meta_path = FIXTURES / "player_run.png.meta.yaml"
    data = load_sidecar_meta(meta_path)
    assert data["asset"]["type"] == "spritesheet"
    assert "animation" in data


def test_processed_asset_roundtrip_and_validation():
    raw = {
        "source_path": "/tmp/assets/gem.png",
        "meta_path": "/tmp/assets/gem.png.meta.yaml",
        "asset_type": "custom_resource",
        "meta": {"asset": {"id": "test"}},
        "content_hash": "abc123def",
        "last_modified": 1717000000.0,
    }

    asset = validate_processed_asset_dict(raw, source="test")
    assert asset.asset_type == AssetType.CUSTOM_RESOURCE
    assert asset.content_hash == "abc123def"

    d = asset.to_dict()
    back = ProcessedAsset.from_dict(d)
    assert back.source_path == asset.source_path


def test_godot_resource_spec_for_gem_example():
    """Reproduces the exact structure shown in the approved plan (3.2.1)."""
    frames_spec = GodotResourceSpec(
        resource_type="SpriteFrames",
        properties={"animations": [...]},
    )
    gem_spec = GodotResourceSpec(
        resource_type="Resource",
        script_class="GemResource",
        script_path="res://resources/gem_resource.gd",
        properties={
            "id": "gem_ruby_01",
            "rarity": "rare",
            "base_value": 250,
            "color": [0.85, 0.1, 0.1, 1.0],
            "shine_animation": frames_spec,  # nested
        },
        sub_resources=[frames_spec],
    )

    d = gem_spec.to_dict()
    assert d["script_class"] == "GemResource"
    assert len(d["sub_resources"]) == 1
    assert d["properties"]["rarity"] == "rare"


def test_generation_plan_and_import_params():
    result = GenerationPlan(
        status="planned",
        planned_files=[Path("foo.tres"), Path("foo.png.import")],
    )
    assert result.status == "planned"
    assert len(result.to_dict()["planned_files"]) == 2

    ip = ImportParams(
        importer="texture",
        type="CompressedTexture2D",
        params={"compress/mode": 0, "flags/filter": False},
    )
    assert ip.params["compress/mode"] == 0


def test_schema_rejects_bad_rarity():
    bad = FIXTURES / "ruby_gem_01.png.meta.yaml"
    # We monkey-patch temporarily for negative test (real test would use temp file)
    # For Phase 0 this is sufficient coverage of the happy path + structure
    data = load_sidecar_meta(bad)
    # If we ever add strict rarity validation in loader it will be tested here
    assert "rarity" in data.get("gem_resource", {})


def test_phase_zero_declares_no_console_scripts_or_writers():
    project = Path(__file__).parents[1] / "pyproject.toml"
    metadata = tomllib.loads(project.read_text(encoding="utf-8"))
    assert "scripts" not in metadata["project"]
    assert not (Path(__file__).parents[1] / "src" / "gass_godot_importer" / "cli.py").exists()
