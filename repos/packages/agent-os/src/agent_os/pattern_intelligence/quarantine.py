"""Quarantine Store for untrusted external pattern inputs."""

from __future__ import annotations

import hashlib
import json
import os
import time
from pathlib import Path
from typing import Any

from agent_os.pattern_intelligence.contracts import PatternSourceV1, TrustTier


class QuarantineStore:
    """Manages raw, untrusted pattern content in isolated storage."""

    def __init__(self, storage_dir: str | Path | None = None):
        if storage_dir is None:
            storage_dir = Path("configs/patterns/quarantine")
        self.storage_dir = Path(storage_dir)
        self.storage_dir.mkdir(parents=True, exist_ok=True)

    def quarantine(
        self,
        raw_content: str,
        provenance: str,
        uri_repository: str,
        commit: str,
        license_name: str,
        trust_tier: str = TrustTier.TIER_C.value,
        metadata: dict[str, Any] | None = None,
    ) -> tuple[str, PatternSourceV1]:
        """Store raw external content securely and return (quarantine_id, PatternSourceV1)."""
        content_bytes = raw_content.encode("utf-8")
        content_hash = hashlib.sha256(content_bytes).hexdigest()
        quarantine_id = f"q-{content_hash[:16]}"

        source = PatternSourceV1(
            provenance=provenance,
            uri_repository=uri_repository,
            commit=commit,
            content_hash=content_hash,
            license=license_name,
            trust_tier=trust_tier,
            update_policy="manual_approval",
            imported_at=time.time(),
        )

        record = {
            "quarantine_id": quarantine_id,
            "raw_content": raw_content,
            "source": source.to_dict(),
            "metadata": metadata or {},
            "quarantined_at": time.time(),
            "status": "quarantined",
        }

        record_file = self.storage_dir / f"{quarantine_id}.json"
        with open(record_file, "w", encoding="utf-8") as f:
            json.dump(record, f, indent=2, ensure_ascii=False)

        return quarantine_id, source

    def get_quarantined(self, quarantine_id: str) -> dict[str, Any] | None:
        """Fetch raw record by quarantine_id."""
        record_file = self.storage_dir / f"{quarantine_id}.json"
        if not record_file.exists():
            return None
        with open(record_file, "r", encoding="utf-8") as f:
            return json.load(f)

    def list_quarantined(self) -> list[dict[str, Any]]:
        """List all quarantined entries."""
        records = []
        for file_path in self.storage_dir.glob("q-*.json"):
            try:
                with open(file_path, "r", encoding="utf-8") as f:
                    records.append(json.load(f))
            except Exception:
                continue
        return records
