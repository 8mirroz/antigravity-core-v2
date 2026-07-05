"""
FolderOrganizer + Match3Policy (MVP stub for Phase 1).

Full 3-axis smart logic, zip analysis, apply() with safe_extract in Phase 3.
Current: basic decision using sanitize + category heuristics. Always supports dry_run.
"""
from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from typing import Any

from .models import GodotAsset, OrganizationDecision
from .utils.sanitize import sanitize_slug


@dataclass
class Match3Policy:
    """Tunable policy (yaml-loadable in future)."""
    addon_boost: float = 0.95
    default_fallback: str = "assets/imported"

    def score(self, asset: GodotAsset, signals: dict[str, Any]) -> dict[str, float]:
        axis1 = 0.9 if asset.category == "addon" or "addon" in (asset.title or "").lower() else 0.4
        axis2 = signals.get("content_score", 0.6)
        axis3 = 0.8 if "4.3" in asset.godot_version_compat else 0.5
        final = (axis1 * 0.5) + (axis2 * 0.3) + (axis3 * 0.2)
        return {"axis1": axis1, "axis2": axis2, "axis3": axis3, "final": round(final, 3)}


class FolderOrganizer:
    """Smart organizer stub. Full implementation later."""

    def __init__(self, library_root: Path, policy: Match3Policy | None = None):
        self.library_root = Path(library_root).resolve()
        self.policy = policy or Match3Policy()

    def decide_placement(
        self,
        zip_path: Path,
        asset: GodotAsset,
        *,
        target_godot_project: Path | None = None,
        dry_run: bool = True,
    ) -> OrganizationDecision:
        slug = sanitize_slug(asset.title or asset.id)
        ver = asset.version.replace(".", "_") if asset.version != "unknown" else "latest"
        base = "addons" if asset.category == "addon" else self.policy.default_fallback
        rel = f"{base}/{slug}-v{ver}"

        # Fake content score for stub (real version will inspect zip without extracting)
        signals = {"content_score": 0.75 if "addon" in rel else 0.55}
        reason = self.policy.score(asset, signals)

        root = target_godot_project or self.library_root
        return OrganizationDecision(
            target_root=root,
            relative_path=rel,
            reason=reason,
            conflicts=[],
            dry_run_preview=dry_run,
            estimated_files=25,
        )

    # apply() and full match-3 zip introspection come in Phase 3
    def apply(self, decision: OrganizationDecision, *, dry_run: bool = False) -> dict[str, Any]:
        if dry_run:
            return {"status": "dry_run", "would_create": str(decision.target_root / decision.relative_path)}
        # Real apply (extract + sidecar + manifest) in Phase 3
        raise NotImplementedError("apply() implemented in Phase 3 per plan")
