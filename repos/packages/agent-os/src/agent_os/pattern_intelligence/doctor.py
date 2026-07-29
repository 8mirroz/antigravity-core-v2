"""Doctor diagnostic checks for Pattern Intelligence registry, index, and locks."""

from __future__ import annotations

from typing import Any

from agent_os.pattern_intelligence.lock import PatternLockManager
from agent_os.pattern_intelligence.registry import PatternRegistry
from agent_os.pattern_intelligence.validator import StaticValidator


class PatternDoctor:
    """Diagnostic tool to verify registry, index, locks, and source integrity."""

    @staticmethod
    def diagnose(
        registry: PatternRegistry,
        lock_manager: PatternLockManager | None = None,
    ) -> dict[str, Any]:
        """Perform comprehensive health check of pattern intelligence components."""
        report: dict[str, Any] = {
            "status": "healthy",
            "registry_patterns_count": 0,
            "issues": [],
            "warnings": [],
            "lock_status": "none",
        }

        # 1. Check Registry & Manifest Integrity
        if not registry.list_patterns():
            registry.load_from_disk()
        patterns = registry.list_patterns()
        report["registry_patterns_count"] = len(patterns)
        known_ids = {p.id for p in patterns}

        for manifest in patterns:
            is_valid, issues = StaticValidator.validate(manifest, known_manifest_ids=known_ids)
            if not is_valid:
                for issue in issues:
                    report["issues"].append(f"Manifest [{manifest.id}]: {issue}")

        # 2. Check Lock File
        if lock_manager is None:
            lock_manager = PatternLockManager()

        lock = lock_manager.load_lock()
        if lock:
            report["lock_status"] = "present"
            is_lock_valid, lock_issues = lock_manager.validate_lock(lock, registry)
            if not is_lock_valid:
                report["issues"].extend([f"Lock issue: {i}" for i in lock_issues])
        else:
            report["lock_status"] = "missing"
            report["warnings"].append("No .agent/patterns.lock.yaml lockfile found")

        if report["issues"]:
            report["status"] = "unhealthy"
        elif report["warnings"]:
            report["status"] = "degraded"

        return report
