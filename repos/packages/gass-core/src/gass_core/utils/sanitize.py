"""
Sanitization helpers (folder slugs, asset names) — snake_case per Godot convention.

Adapted from sandbox/importers/bulk_import.py sanitize_id.
"""
from __future__ import annotations

import re


def sanitize_slug(name: str) -> str:
    """Produce safe snake_case folder name from arbitrary title/id."""
    if not name:
        return "unnamed-asset"
    s = re.sub(r"[^a-zA-Z0-9_-]+", "-", name.strip().lower())
    s = re.sub(r"-+", "-", s).strip("-")
    # Godot prefers snake_case for most things
    s = s.replace("-", "_")
    return s or "unnamed-asset"
