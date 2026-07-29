"""GASS Core — Godot Asset Smart System (Downloader + Folder Organizer).

Production-grade, dry-run-first, Registry-integrated library.
See README.md and approved implementation plan for details.
"""
from __future__ import annotations

__version__ = "0.1.0"

# Phase 1 exports (expanded in later phases)
from .exceptions import (
    AssetDownloadError,
    DryRunOnlyError,
    DuplicateAssetError,
    GASSBaseError,
    OrganizationError,
    RegistryError,
    UnsafeZipError,
)
from .models import (
    GASSManifestEntry,
    GodotAsset,
    OrganizationDecision,
    SourceTag,
)
from .contracts import (
    DownloadInput,
    DownloadResult,
    OrganizeInput,
    OrganizeResult,
)
from .organizer import FolderOrganizer, Match3Policy
from .registry import GASSRegistry

__all__ = [
    "__version__",
    "GASSBaseError",
    "AssetDownloadError",
    "DuplicateAssetError",
    "UnsafeZipError",
    "DryRunOnlyError",
    "OrganizationError",
    "RegistryError",
    "SourceTag",
    "GodotAsset",
    "OrganizationDecision",
    "GASSManifestEntry",
    "GASSRegistry",
    "FolderOrganizer",
    "Match3Policy",
    "DownloadInput",
    "DownloadResult",
    "OrganizeInput",
    "OrganizeResult",
]
