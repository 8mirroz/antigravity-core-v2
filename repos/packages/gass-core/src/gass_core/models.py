"""
GASS Core domain models (dataclasses with strict validation + serialization).

Follows agent-os/contracts patterns: versioned, to_dict/from_dict, frozen-friendly.
No external deps beyond stdlib + typing.
"""
from __future__ import annotations

from dataclasses import asdict, dataclass, field
from pathlib import Path
from typing import Any


VALID_TIERS = {"Tier A", "Tier B", "Tier C"}


@dataclass
class SourceTag:
    """Provenance + trust tag for any downloaded/organized asset (inspired by source_trust.py)."""
    provider: str
    url: str
    author: str
    license: str
    tier: str = "Tier C"
    id: str | None = None
    fetched_at: str | None = None

    def __post_init__(self):
        if self.tier not in VALID_TIERS:
            raise ValueError(f"Invalid source tier {self.tier!r}. Must be one of {VALID_TIERS}")
        if not self.provider or not self.url or not self.author or not self.license:
            raise ValueError("SourceTag requires provider, url, author, license")

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> SourceTag:
        return cls(**{k: v for k, v in data.items() if k in cls.__dataclass_fields__})


@dataclass
class GodotAsset:
    """Canonical representation of a Godot 4 asset (from any source)."""
    id: str
    title: str
    godot_version_compat: str  # e.g. "4.3", "4.2+"
    category: str  # addon | project_template | asset_pack | etc.
    download_url: str
    source: SourceTag
    version: str = "unknown"
    download_hash: str | None = None  # sha256 if provided by source

    def __post_init__(self):
        if not self.id or not self.title or not self.download_url or not self.source:
            raise ValueError("GodotAsset requires id, title, download_url, source")
        if not self.godot_version_compat:
            raise ValueError("godot_version_compat is required")

    def to_dict(self) -> dict[str, Any]:
        d = asdict(self)
        d["source"] = self.source.to_dict()
        return d

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> GodotAsset:
        src_data = data.get("source", {})
        source = SourceTag.from_dict(src_data) if src_data else None  # type: ignore
        if source is None:
            raise ValueError("GodotAsset.from_dict requires valid 'source'")
        return cls(
            id=data["id"],
            title=data["title"],
            godot_version_compat=data["godot_version_compat"],
            category=data.get("category", "unknown"),
            download_url=data["download_url"],
            source=source,
            version=data.get("version", "unknown"),
            download_hash=data.get("download_hash"),
        )


@dataclass
class OrganizationDecision:
    """Result of smart match-3 placement logic. Always safe to serialize."""
    target_root: Path
    relative_path: str  # e.g. "addons/my-addon-v1.2.3" or "assets/imported/foo-v0.9"
    reason: dict[str, float]  # match3_scores: axis1, axis2, axis3, final
    conflicts: list[str] = field(default_factory=list)
    dry_run_preview: bool = False
    estimated_files: int | None = None
    estimated_size_bytes: int | None = None

    def to_dict(self) -> dict[str, Any]:
        d = asdict(self)
        d["target_root"] = str(self.target_root)
        return d

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> OrganizationDecision:
        return cls(
            target_root=Path(data["target_root"]),
            relative_path=data["relative_path"],
            reason=data["reason"],
            conflicts=data.get("conflicts", []),
            dry_run_preview=data.get("dry_run_preview", False),
            estimated_files=data.get("estimated_files"),
            estimated_size_bytes=data.get("estimated_size_bytes"),
        )


@dataclass
class GASSManifestEntry:
    """Single entry in the append-only GASS registry manifest (for versioning + dedup + audit)."""
    asset_id: str
    slug: str
    version: str
    sha256: str
    source_tag: dict[str, Any]
    organized_path: str
    organized_at: str
    match3_scores: dict[str, float] | None = None
    extra: dict[str, Any] = field(default_factory=dict)

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> GASSManifestEntry:
        return cls(**{k: v for k, v in data.items() if k in cls.__dataclass_fields__})
