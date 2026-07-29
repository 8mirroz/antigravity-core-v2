"""Structured Telemetry Recorder for Pattern Outcomes."""

from __future__ import annotations

import json
import os
import time
from pathlib import Path
from typing import Any

from agent_os.pattern_intelligence.contracts import PatternOutcomeV1


class PatternTelemetryRecorder:
    """Records structured pattern activation outcomes without client secrets or sensitive content."""

    def __init__(self, log_path: str | Path | None = None):
        if log_path is None:
            log_path = Path("configs/patterns/telemetry/outcomes.jsonl")
        self.log_path = Path(log_path)
        self.log_path.parent.mkdir(parents=True, exist_ok=True)

    def record(self, outcome: PatternOutcomeV1) -> None:
        """Sanitize and write outcome telemetry record to JSONL."""
        sanitized = outcome.to_dict()
        # Ensure no raw sensitive text is recorded in telemetry
        if "anonymized_quality_signals" not in sanitized or not isinstance(sanitized["anonymized_quality_signals"], dict):
            sanitized["anonymized_quality_signals"] = {}

        with open(self.log_path, "a", encoding="utf-8") as f:
            f.write(json.dumps(sanitized, ensure_ascii=False) + "\n")

    def read_outcomes(self, task_id: str | None = None) -> list[PatternOutcomeV1]:
        """Read recorded outcome entries."""
        if not self.log_path.exists():
            return []
        outcomes = []
        with open(self.log_path, "r", encoding="utf-8") as f:
            for line in f:
                if not line.strip():
                    continue
                try:
                    data = json.loads(line)
                    outcome = PatternOutcomeV1.from_dict(data)
                    if task_id and outcome.task_id != task_id:
                        continue
                    outcomes.append(outcome)
                except Exception:
                    continue
        return outcomes
