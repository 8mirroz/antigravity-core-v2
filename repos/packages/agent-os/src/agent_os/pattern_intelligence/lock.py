"""Project Pattern Lock Manager for reproducibility and project projections."""

from __future__ import annotations

import hashlib
import json
import os
import time
from pathlib import Path
from typing import Any

import yaml

from agent_os.pattern_intelligence.contracts import (
    LifecycleState,
    PatternLockV1,
    PatternManifestV1,
)
from agent_os.pattern_intelligence.registry import PatternRegistry


class PatternLockManager:
    """Manages reading, writing, building, and validating project .agent/patterns.lock.yaml files."""

    DEFAULT_LOCK_PATH = Path(".agent/patterns.lock.yaml")

    def __init__(self, lock_path: str | Path | None = None):
        if lock_path is None:
            curr = Path.cwd()
            found = None
            for p in [curr] + list(curr.parents):
                if (p / self.DEFAULT_LOCK_PATH).exists():
                    found = p / self.DEFAULT_LOCK_PATH
                    break
            self.lock_path = found or (curr / self.DEFAULT_LOCK_PATH)
        else:
            self.lock_path = Path(lock_path)

    def load_lock(self) -> PatternLockV1 | None:
        """Load lockfile from disk if present."""
        if not self.lock_path.exists():
            return None
        try:
            with open(self.lock_path, "r", encoding="utf-8") as f:
                data = yaml.safe_load(f)
                if isinstance(data, dict):
                    return PatternLockV1.from_dict(data)
        except Exception:
            return None
        return None

    def save_lock(self, lock: PatternLockV1) -> None:
        """Save PatternLockV1 to YAML file."""
        self.lock_path.parent.mkdir(parents=True, exist_ok=True)
        lock.updated_at = time.time()
        with open(self.lock_path, "w", encoding="utf-8") as f:
            yaml.safe_dump(lock.to_dict(), f, sort_keys=False)

    def create_baseline_lock(
        self,
        registry: PatternRegistry,
        project_type: str = "general",
        stack: list[str] | None = None,
    ) -> PatternLockV1:
        """Build and save a baseline .agent/patterns.lock.yaml using approved registry patterns."""
        approved_patterns = registry.list_patterns(state=LifecycleState.APPROVED.value)

        locked_patterns: dict[str, dict[str, Any]] = {}
        index_contents = []

        for manifest in approved_patterns:
            locked_patterns[manifest.id] = {
                "version": manifest.version,
                "immutable_digest": manifest.immutable_digest,
                "kind": manifest.kind,
                "state": manifest.state,
                "token_cost": manifest.token_cost,
            }
            index_contents.append(f"{manifest.id}:{manifest.version}:{manifest.immutable_digest}")

        policy_index_digest = hashlib.sha256(";".join(sorted(index_contents)).encode("utf-8")).hexdigest()

        lock = PatternLockV1(
            version="1.0",
            policy_index_digest=policy_index_digest,
            locked_patterns=locked_patterns,
            project_overrides={},
            created_at=time.time(),
            updated_at=time.time(),
        )

        self.save_lock(lock)
        return lock

    def validate_lock(
        self,
        lock: PatternLockV1,
        registry: PatternRegistry,
    ) -> tuple[bool, list[str]]:
        """Validate lock integrity against registry."""
        issues = []

        for pid, locked_info in lock.locked_patterns.items():
            version = locked_info.get("version")
            digest = locked_info.get("immutable_digest")

            manifest = registry.get_pattern(pid, version)
            if not manifest:
                issues.append(f"Locked pattern '{pid}' version '{version}' missing from registry")
                continue

            if manifest.state == LifecycleState.REVOKED.value:
                issues.append(f"Locked pattern '{pid}' has been REVOKED in registry")

            if digest and manifest.immutable_digest != digest:
                issues.append(f"Locked pattern '{pid}' digest mismatch: lock has '{digest}', registry has '{manifest.immutable_digest}'")

        # Validate project overrides safety rules
        for pid, override in lock.project_overrides.items():
            manifest = registry.get_pattern(pid)
            if manifest and manifest.state == LifecycleState.REVOKED.value and override.get("enabled") is True:
                issues.append(f"Project override attempts to enable REVOKED pattern '{pid}'")

        is_valid = len(issues) == 0
        return is_valid, issues
