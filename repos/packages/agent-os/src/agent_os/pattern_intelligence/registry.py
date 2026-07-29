"""Global Layered Pattern Registry for Agent OS."""

from __future__ import annotations

import json
import os
from pathlib import Path
from typing import Any

from agent_os.pattern_intelligence.contracts import (
    LifecycleState,
    PatternManifestV1,
    TrustTier,
)


class PatternRegistry:
    """Manages the global registry of approved, shadow, candidate, and revoked patterns."""

    def __init__(self, registry_dir: str | Path | None = None):
        if registry_dir is None:
            curr = Path.cwd()
            rel_path = Path("configs/patterns/registry")
            found = None
            for p in [curr] + list(curr.parents):
                if (p / rel_path).exists():
                    found = p / rel_path
                    break
            self.registry_dir = found or (curr / rel_path)
        else:
            self.registry_dir = Path(registry_dir)
        self.registry_dir.mkdir(parents=True, exist_ok=True)

        self._patterns: dict[str, PatternManifestV1] = {}  # id -> latest manifest
        self._digest_index: dict[str, PatternManifestV1] = {}  # digest -> manifest
        self._versions: dict[str, dict[str, PatternManifestV1]] = {}  # id -> {version -> manifest}

    def register(self, manifest: PatternManifestV1, save: bool = True) -> bool:
        """Register or update a pattern manifest in the memory registry."""
        pid = manifest.id
        ver = manifest.version
        digest = manifest.immutable_digest

        self._patterns[pid] = manifest

        if pid not in self._versions:
            self._versions[pid] = {}
        self._versions[pid][ver] = manifest

        if digest:
            self._digest_index[digest] = manifest

        if save:
            self.save_manifest(manifest)

        return True

    def get_pattern(self, pattern_id: str, version: str | None = None) -> PatternManifestV1 | None:
        """Retrieve pattern manifest by ID and optional version."""
        if version and pattern_id in self._versions:
            return self._versions[pattern_id].get(version)
        return self._patterns.get(pattern_id)

    def get_by_digest(self, digest: str) -> PatternManifestV1 | None:
        """Retrieve pattern by immutable SHA-256 digest."""
        return self._digest_index.get(digest)

    def list_patterns(
        self,
        state: str | None = None,
        kind: str | None = None,
        trust_tier: str | None = None,
    ) -> list[PatternManifestV1]:
        """List patterns filtered by state, kind, or trust tier."""
        results = []
        for manifest in self._patterns.values():
            if state and manifest.state != state:
                continue
            if kind and manifest.kind != kind:
                continue
            if trust_tier and manifest.source and manifest.source.trust_tier != trust_tier:
                continue
            results.append(manifest)
        return results

    def update_state(self, pattern_id: str, new_state: str, version: str | None = None) -> bool:
        """Transition pattern state (candidate -> shadow -> approved -> deprecated -> revoked)."""
        manifest = self.get_pattern(pattern_id, version)
        if not manifest:
            return False

        if new_state not in [s.value for s in LifecycleState]:
            raise ValueError(f"Invalid lifecycle state '{new_state}'")

        manifest.state = new_state
        self.save_manifest(manifest)
        return True

    def save_manifest(self, manifest: PatternManifestV1) -> None:
        """Persist manifest JSON to registry directory."""
        file_name = f"{manifest.id}_{manifest.version}.json".replace("/", "_")
        file_path = self.registry_dir / file_name
        with open(file_path, "w", encoding="utf-8") as f:
            json.dump(manifest.to_dict(), f, indent=2, ensure_ascii=False)

    def load_from_disk(self) -> int:
        """Load all manifest JSON files from registry directory."""
        count = 0
        for file_path in self.registry_dir.glob("*.json"):
            try:
                with open(file_path, "r", encoding="utf-8") as f:
                    data = json.load(f)
                    manifest = PatternManifestV1.from_dict(data)
                    self.register(manifest, save=False)
                    count += 1
            except Exception:
                continue
        return count

    def rebuild_index(self) -> int:
        """Rebuild memory index from disk manifests."""
        self._patterns.clear()
        self._digest_index.clear()
        self._versions.clear()
        return self.load_from_disk()
