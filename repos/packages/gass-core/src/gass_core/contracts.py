"""
Typed contracts (input/output) for Downloader, Organizer, Registry.

Versioned. Follow agent-os style exactly. No heavy validation here (models handle it).
"""
from __future__ import annotations

from dataclasses import asdict, dataclass, field
from pathlib import Path
from typing import Any


@dataclass
class DownloadInput:
    asset_id: str
    target_version: str | None = None
    dry_run: bool = False
    force: bool = False  # bypass some dedup checks (rare)

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


@dataclass
class DownloadResult:
    status: str  # "ok" | "dry_run" | "duplicate" | "error"
    asset_id: str
    temp_path: str | None = None
    sha256: str | None = None
    metadata: dict[str, Any] = field(default_factory=dict)
    error: str | None = None
    version: str = "1.0"

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


@dataclass
class OrganizeInput:
    zip_path: Path
    asset_meta: dict[str, Any] | None = None  # serialized GodotAsset
    target_godot_project: Path | None = None
    dry_run: bool = False
    policy_name: str = "default_match3"

    def to_dict(self) -> dict[str, Any]:
        d = asdict(self)
        d["zip_path"] = str(self.zip_path)
        if self.target_godot_project:
            d["target_godot_project"] = str(self.target_godot_project)
        return d


@dataclass
class OrganizeResult:
    status: str  # "ok" | "dry_run" | "duplicate" | "conflict" | "error"
    decision: dict[str, Any] | None = None  # serialized OrganizationDecision
    manifest_entry_id: str | None = None
    applied_path: str | None = None
    error: str | None = None
    version: str = "1.0"

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)
