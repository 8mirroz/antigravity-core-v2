"""
GASS Godot 4 Importer

Phase 0 contracts and sidecar-schema validation for a future Godot 4 importer.

Designed for:
- Strong contracts and schema validation
- No writer, importer, Godot invocation, or console entry point

Future phases may add handlers and writers after separate approval.
"""

__version__ = "0.1.0"

from .contracts import (
    AssetType,
    ProcessedAsset,
    GodotResourceSpec,
    ImportParams,
    GenerationPlan,
)

__all__ = [
    "AssetType",
    "ProcessedAsset",
    "GodotResourceSpec",
    "ImportParams",
    "GenerationPlan",
    "__version__",
]
