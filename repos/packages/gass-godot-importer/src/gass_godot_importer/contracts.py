"""
Typed contracts for GASS Godot 4 Importer.

All inputs/outputs are explicit dataclasses with validation.
This is the single source of truth (higher priority than narrative docs).

Follows antigravity-core conventions:
- frozen where possible
- to_dict()
- explicit from_dict() with clear error messages
- minimal magic
"""

from __future__ import annotations

from dataclasses import asdict, dataclass, field
from enum import Enum
from pathlib import Path
from typing import Any, Literal


class AssetType(str, Enum):
    """Supported high-level asset categories (extensible via registry)."""
    TEXTURE = "texture"
    SPRITESHEET = "spritesheet"
    CUSTOM_RESOURCE = "custom_resource"  # GemResource, QuestItem, etc.
    AUDIO = "audio"
    # Future: MODEL, FONT, TILESET, etc.


@dataclass(frozen=True)
class ProcessedAsset:
    """Normalized representation of an upstream processed asset + sidecar metadata."""
    source_path: Path
    meta_path: Path
    asset_type: AssetType
    meta: dict[str, Any]          # Already validated against schema
    content_hash: str
    last_modified: float = 0.0

    def to_dict(self) -> dict[str, Any]:
        d = asdict(self)
        d["source_path"] = str(self.source_path)
        d["meta_path"] = str(self.meta_path)
        d["asset_type"] = self.asset_type.value
        return d

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> ProcessedAsset:
        return cls(
            source_path=Path(data["source_path"]),
            meta_path=Path(data["meta_path"]),
            asset_type=AssetType(data["asset_type"]),
            meta=data["meta"],
            content_hash=data["content_hash"],
            last_modified=float(data.get("last_modified", 0.0)),
        )


@dataclass
class GodotResourceSpec:
    """
    Universal spec for generating one .tres resource (including custom classes).

    Example for GemResource:
        GodotResourceSpec(
            resource_type="Resource",
            script_class="GemResource",
            script_path="res://resources/gem_resource.gd",
            properties={"id": "gem_ruby_01", "rarity": "rare", "color": [0.85, 0.1, 0.1, 1.0]},
            sub_resources=[sprite_frames_spec]
        )
    """
    resource_type: str                      # "CompressedTexture2D", "SpriteFrames", "Resource"
    script_class: str | None = None         # "GemResource"
    script_path: str | None = None          # "res://resources/gem_resource.gd"
    properties: dict[str, Any] = field(default_factory=dict)
    sub_resources: list[GodotResourceSpec] = field(default_factory=list)
    uid: str | None = None                  # placeholder recommended; Godot will stabilize on --import

    def to_dict(self) -> dict[str, Any]:
        return {
            "resource_type": self.resource_type,
            "script_class": self.script_class,
            "script_path": self.script_path,
            "properties": self.properties,
            "sub_resources": [sr.to_dict() for sr in self.sub_resources],
            "uid": self.uid,
        }


@dataclass
class ImportParams:
    """Exact data for a .import file ([remap] + [deps] + [params])."""
    importer: str
    type: str                       # resulting Godot type, e.g. "CompressedTexture2D"
    params: dict[str, Any] = field(default_factory=dict)

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


@dataclass
class GenerationPlan:
    """A Phase 0 preview; it cannot create, update, or import files."""
    status: Literal["planned", "unsupported", "validation_error"]
    planned_files: list[Path] = field(default_factory=list)
    errors: list[str] = field(default_factory=list)
    manifest_entry: dict[str, Any] | None = None

    def to_dict(self) -> dict[str, Any]:
        d = asdict(self)
        d["planned_files"] = [str(p) for p in self.planned_files]
        return d


# === Validation helpers (strict, explicit errors) ===

def validate_asset_type(value: str) -> AssetType:
    try:
        return AssetType(value)
    except ValueError as exc:
        raise ValueError(
            f"Invalid asset_type '{value}'. Allowed: {[e.value for e in AssetType]}"
        ) from exc


def validate_processed_asset_dict(data: dict[str, Any], *, source: str = "unknown") -> ProcessedAsset:
    """Strict validation for loading from manifest / tests."""
    required = {"source_path", "meta_path", "asset_type", "meta", "content_hash"}
    missing = required - data.keys()
    if missing:
        raise ValueError(f"Invalid ProcessedAsset from {source}: missing keys {missing}")

    asset_type = validate_asset_type(data["asset_type"])

    if not isinstance(data["meta"], dict):
        raise ValueError(f"Invalid ProcessedAsset from {source}: meta must be dict")

    return ProcessedAsset(
        source_path=Path(data["source_path"]),
        meta_path=Path(data["meta_path"]),
        asset_type=asset_type,
        meta=data["meta"],
        content_hash=str(data["content_hash"]),
        last_modified=float(data.get("last_modified", 0.0)),
    )
