"""
GASS Godot 4 Importer

Extensible Python module for generating Godot 4 resources (.tres, .import files, 
SpriteFrames, custom Resources like GemResource) from processed assets with 
sidecar .meta.yaml metadata.

Designed for:
- Headless Godot 4 CI/CD (--headless --import)
- Strong contracts and validation (zero hallucination)
- 10x scalability via registry + incremental manifest
- Full reversibility (dry-run, content-hash based)

Follows antigravity-core patterns: contracts, config-backed registry, ABC handlers.
"""

__version__ = "0.1.0"

from .contracts import (
    AssetType,
    ProcessedAsset,
    GodotResourceSpec,
    ImportParams,
    GenerationResult,
)

__all__ = [
    "AssetType",
    "ProcessedAsset",
    "GodotResourceSpec",
    "ImportParams",
    "GenerationResult",
    "__version__",
]
