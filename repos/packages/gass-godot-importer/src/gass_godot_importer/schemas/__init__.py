"""
Schema definitions and loaders for GASS Godot Importer sidecar metadata.

Current: lightweight YAML-based + manual validation (no hard dependency on jsonschema).
Optional 'validation' extra can upgrade to full JSON Schema enforcement.
"""

from pathlib import Path
from typing import Any

import yaml

from ..contracts import AssetType, validate_asset_type


def load_sidecar_meta(meta_path: Path) -> dict[str, Any]:
    """Load and perform basic structural validation of a .meta.yaml sidecar."""
    if not meta_path.exists():
        raise FileNotFoundError(f"Sidecar metadata not found: {meta_path}")

    try:
        with open(meta_path, "r", encoding="utf-8") as f:
            data = yaml.safe_load(f) or {}
    except Exception as exc:
        raise ValueError(f"Failed to parse YAML sidecar {meta_path}: {exc}") from exc

    _validate_basic_structure(data, source=str(meta_path))
    return data


def _validate_basic_structure(data: dict[str, Any], *, source: str) -> None:
    """Lightweight validation aligned with asset_meta.schema.yaml (v1)."""
    if not isinstance(data, dict):
        raise ValueError(f"{source}: root must be a mapping")

    if data.get("schema_version") != "gass.meta/v1":
        raise ValueError(f"{source}: schema_version must be exactly 'gass.meta/v1'")

    asset = data.get("asset")
    if not isinstance(asset, dict):
        raise ValueError(f"{source}: 'asset' section is required and must be a mapping")

    required_asset = {"id", "type", "source_files"}
    missing = required_asset - asset.keys()
    if missing:
        raise ValueError(f"{source}: asset section missing required keys: {missing}")

    # Validate asset type
    validate_asset_type(asset["type"])

    # Domain-specific light checks (GemResource example)
    if asset["type"] == "custom_resource" and "gem_resource" in data:
        gem = data["gem_resource"]
        if not isinstance(gem, dict):
            raise ValueError(f"{source}: gem_resource must be a mapping when present")
        if "rarity" in gem and gem["rarity"] not in {
            "common", "uncommon", "rare", "legendary", "mythic"
        }:
            raise ValueError(f"{source}: invalid gem rarity: {gem['rarity']}")

    # Allow future sections
