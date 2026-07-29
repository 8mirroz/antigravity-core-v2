"""Adapter for pinned f/prompts.chat OSS dataset snapshot."""

from __future__ import annotations

import csv
import io
from pathlib import Path
from typing import Any

from agent_os.pattern_intelligence.contracts import (
    ActivationMode,
    LifecycleState,
    PatternKind,
    PatternManifestV1,
    TrustTier,
)
from agent_os.pattern_intelligence.normalizer import PatternNormalizer
from agent_os.pattern_intelligence.quarantine import QuarantineStore
from agent_os.pattern_intelligence.registry import PatternRegistry
from agent_os.pattern_intelligence.validator import StaticValidator


class PromptsChatAdapter:
    """Imports and processes pinned f/prompts.chat CSV snapshots into quarantine and registry."""

    PINNED_COMMIT = "f-prompts-chat-pinned-2026"

    def __init__(
        self,
        registry: PatternRegistry,
        quarantine_store: QuarantineStore | None = None,
    ):
        self.registry = registry
        self.quarantine_store = quarantine_store or QuarantineStore()

    def import_from_csv(
        self,
        csv_filepath_or_str: str | Path,
        trust_tier: str = TrustTier.TIER_B.value,
        auto_approve_safe: bool = False,
    ) -> dict[str, int]:
        """Read CSV snapshot, quarantine raw text, normalize, validate, and register."""
        stats = {
            "total_rows": 0,
            "quarantined": 0,
            "imported": 0,
            "rejected": 0,
        }

        content = ""
        csv_path = Path(csv_filepath_or_str)
        if csv_path.exists():
            with open(csv_path, "r", encoding="utf-8") as f:
                content = f.read()
        else:
            content = str(csv_filepath_or_str)

        reader = csv.DictReader(io.StringIO(content))
        for idx, row in enumerate(reader):
            stats["total_rows"] += 1
            act = row.get("act", "").strip() or f"PromptRole-{idx+1}"
            raw_prompt = row.get("prompt", "").strip()

            if not raw_prompt:
                continue

            # 1. Quarantine raw prompt text
            q_id, source = self.quarantine_store.quarantine(
                raw_content=raw_prompt,
                provenance="f/prompts.chat",
                uri_repository="https://github.com/f/prompts.chat",
                commit=self.PINNED_COMMIT,
                license_name="CC0",
                trust_tier=trust_tier,
                metadata={"act": act, "row_idx": idx},
            )
            stats["quarantined"] += 1

            pattern_id = f"pc-{act.lower().replace(' ', '-').replace('/', '-')[:30]}"

            # 2. Normalize raw prompt into clean manifest
            target_state = LifecycleState.APPROVED.value if auto_approve_safe else LifecycleState.SHADOW.value
            manifest = PatternNormalizer.normalize(
                pattern_id=pattern_id,
                name=f"prompts.chat: {act}",
                raw_text=raw_prompt,
                source=source,
                kind=PatternKind.PROMPT_FRAGMENT.value,
                activation_mode=ActivationMode.SUGGEST.value,
                version="1.0.0",
                override_state=target_state,
            )

            # 3. Static Validation
            is_valid, issues = StaticValidator.validate(manifest)
            if not is_valid:
                stats["rejected"] += 1
                continue

            # 4. Register Manifest
            self.registry.register(manifest, save=True)
            stats["imported"] += 1

        return stats
