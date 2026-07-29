"""Adapters for importing zanwei/design-dna format and legacy visual DNA profiles."""

from datetime import datetime, timezone
from typing import Any, Dict, List, Optional, Tuple

from .models import BaselineDNA
from .storage import compute_baseline_sha256


def normalize_external_dna(data: Dict[str, Any], sources: Optional[List[Dict[str, str]]] = None) -> BaselineDNA:
    """Normalizes an external design DNA structure (e.g., zanwei format, custom json, or extracted metadata)
    into a versioned BaselineDNA model.
    """
    if not isinstance(data, dict):
        raise ValueError("Invalid DNA data: payload must be a JSON dictionary object.")

    # Extract tokens if present, or construct tokens from top-level structures
    raw_tokens = data.get("tokens", {})
    raw_visual_lang = data.get("visual_language") or data.get("visualLanguage") or {}
    raw_effects = data.get("effects", {})
    raw_components = data.get("components", {})

    # If tokens structure is empty but top-level contains color_palette/typography/etc., normalize them
    colors = raw_tokens.get("colors") or data.get("color_palette") or data.get("colorPalette") or {}
    typography = raw_tokens.get("typography") or data.get("typography") or {}
    radii = raw_tokens.get("radii") or raw_visual_lang.get("radii") or {}
    shadows = raw_tokens.get("shadows") or raw_visual_lang.get("shadows") or {}
    spacing = raw_tokens.get("spacing") or raw_visual_lang.get("spacing") or {}

    tokens = {
        "colors": colors,
        "typography": typography,
        "radii": radii,
        "shadows": shadows,
        "spacing": spacing,
    }
    # Preserve any additional token categories
    for key, val in raw_tokens.items():
        if key not in tokens:
            tokens[key] = val

    visual_language = {}
    if isinstance(raw_visual_lang, dict):
        visual_language = {k: v for k, v in raw_visual_lang.items() if k not in ("radii", "shadows", "spacing")}

    captured_at = data.get("captured_at") or datetime.now(timezone.utc).isoformat()
    sha256 = compute_baseline_sha256(tokens, visual_language, raw_effects, raw_components)

    normalized_sources = sources or data.get("sources") or []

    return BaselineDNA(
        version=str(data.get("version", "1.0")),
        captured_at=captured_at,
        sha256=sha256,
        sources=normalized_sources,
        tokens=tokens,
        visual_language=visual_language,
        effects=raw_effects,
        components=raw_components,
    )


def import_from_legacy_registry(legacy_data: Dict[str, Any], entry_key: Optional[str] = None) -> BaselineDNA:
    """Imports a profile from legacy registry format (e.g. visual_dna_memory.json)."""
    if not isinstance(legacy_data, dict) or not legacy_data:
        raise ValueError("Legacy registry data is empty or invalid.")

    target_key = entry_key
    if not target_key:
        target_key = next(iter(legacy_data.keys()))

    if target_key not in legacy_data:
        raise ValueError(f"Entry key '{target_key}' not found in legacy registry data.")

    item = legacy_data[target_key]
    dna_content = item.get("visual_dna") or item.get("visualDNA") or item

    sources = [{"type": "legacy_registry", "reference": target_key}]
    return normalize_external_dna(dna_content, sources=sources)
