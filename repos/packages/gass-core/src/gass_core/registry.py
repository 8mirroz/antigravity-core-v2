"""
GASSRegistry — local append-only manifest store for organized Godot assets.

Provides deduplication, versioning lookup, source tagging, and future bridge to main AssetRegistry.
Modeled directly on wiki_core manifest handling + active_set .active_set_manifest.json patterns.
Safe, no network, fully testable with tmp dirs.
"""
from __future__ import annotations

import json
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from .exceptions import RegistryError
from .models import GASSManifestEntry


class GASSRegistry:
    """Core registry for GASS assets. Manifest lives at <library_root>/.gass/manifest.jsonl"""

    def __init__(self, library_root: Path):
        self.library_root = Path(library_root).resolve()
        self.manifest_dir = self.library_root / ".gass"
        self.manifest_path = self.manifest_dir / "manifest.jsonl"
        self._ensure_dirs()

    def _ensure_dirs(self) -> None:
        self.manifest_dir.mkdir(parents=True, exist_ok=True)
        if not self.manifest_path.exists():
            self.manifest_path.touch()

    def _now(self) -> str:
        return datetime.now(tz=timezone.utc).isoformat()

    def _read_all_entries(self) -> list[dict[str, Any]]:
        entries: list[dict[str, Any]] = []
        if not self.manifest_path.exists():
            return entries
        with self.manifest_path.open("r", encoding="utf-8") as f:
            for line in f:
                line = line.strip()
                if line:
                    try:
                        entries.append(json.loads(line))
                    except json.JSONDecodeError:
                        continue
        return entries

    def _append_entry(self, entry: dict[str, Any]) -> None:
        with self.manifest_path.open("a", encoding="utf-8") as f:
            f.write(json.dumps(entry, ensure_ascii=False, separators=(",", ":")) + "\n")

    def register(self, entry: GASSManifestEntry | dict[str, Any]) -> str:
        """Append entry. Returns entry id (for now just sha256 prefix)."""
        if isinstance(entry, GASSManifestEntry):
            data = entry.to_dict()
        else:
            data = dict(entry)

        if not data.get("sha256"):
            raise RegistryError("Manifest entry requires sha256 for dedup")

        self._append_entry(data)
        return data["sha256"][:16]

    def find_by_hash(self, sha256: str) -> dict[str, Any] | None:
        for e in self._read_all_entries():
            if e.get("sha256") == sha256:
                return e
        return None

    def find_duplicates(self, query: dict[str, Any]) -> list[dict[str, Any]]:
        """Return existing entries that match dedup keys (sha256 primary)."""
        sha = query.get("sha256")
        if not sha:
            return []
        return [e for e in self._read_all_entries() if e.get("sha256") == sha]

    def list_versions(self, slug: str) -> list[str]:
        return sorted(
            {e["version"] for e in self._read_all_entries() if e.get("slug") == slug},
            key=lambda v: v,
        )

    def export_for_main_registry(self) -> list[dict[str, Any]]:
        """Lightweight export for optional bridge into AssetRegistry (future)."""
        return [
            {
                "name": f"gass:{e.get('slug')}",
                "type": "godot_asset",
                "version": e.get("version"),
                "source": e.get("source_tag"),
                "path": e.get("organized_path"),
                "sha256": e.get("sha256"),
            }
            for e in self._read_all_entries()
        ]

    def doctor(self) -> dict[str, Any]:
        """Lightweight health check (analog to wiki_core.doctor)."""
        exists = self.manifest_path.exists()
        count = len(self._read_all_entries())
        return {
            "status": "ok" if exists else "warn",
            "manifest_path": str(self.manifest_path),
            "entry_count": count,
            "library_root": str(self.library_root),
        }
