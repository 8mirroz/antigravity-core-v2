"""Storage utilities for reading/writing .design/ repository profile directory."""

import hashlib
import json
import os
from typing import Any, Dict, List, Tuple

from .models import (
    BaselineDNA,
    DecisionRecord,
    EffectiveDNA,
    FeedbackEvent,
    ImplementationMapping,
)

DESIGN_DIR_NAME = ".design"
BASELINE_FILE = "design-dna.json"
FEEDBACK_FILE = "feedback-events.jsonl"
DECISIONS_FILE = "decisions.jsonl"
EFFECTIVE_FILE = "effective-design-dna.json"
IMPLEMENTATION_FILE = "implementation.json"


def get_design_path(base_dir: str) -> str:
    """Returns absolute path to .design/ directory within base_dir."""
    return os.path.abspath(os.path.join(base_dir, DESIGN_DIR_NAME))


def compute_baseline_sha256(tokens: Dict[str, Any], visual_language: Dict[str, Any], effects: Dict[str, Any], components: Dict[str, Any]) -> str:
    """Computes a deterministic SHA-256 hash for baseline content."""
    payload = {
        "tokens": tokens,
        "visual_language": visual_language,
        "effects": effects,
        "components": components,
    }
    raw_bytes = json.dumps(payload, sort_keys=True, ensure_ascii=False).encode("utf-8")
    return hashlib.sha256(raw_bytes).hexdigest()


def ensure_design_dir(base_dir: str) -> str:
    """Ensures .design/ directory exists."""
    design_dir = get_design_path(base_dir)
    os.makedirs(design_dir, exist_ok=True)
    return design_dir


def read_json_file(file_path: str) -> Dict[str, Any]:
    """Reads a JSON file."""
    if not os.path.exists(file_path):
        raise FileNotFoundError(f"Missing required design DNA file: {file_path}")
    with open(file_path, "r", encoding="utf-8") as f:
        return json.load(f)


def write_json_file(file_path: str, data: Dict[str, Any]) -> None:
    """Writes data to a JSON file formatted with 2-space indentation."""
    os.makedirs(os.path.dirname(file_path), exist_ok=True)
    with open(file_path, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2, ensure_ascii=False)
        f.write("\n")


def read_jsonl_file(file_path: str) -> List[Dict[str, Any]]:
    """Reads a JSON Lines (.jsonl) file into a list of dicts."""
    if not os.path.exists(file_path):
        return []
    records = []
    with open(file_path, "r", encoding="utf-8") as f:
        for line in f:
            line_str = line.strip()
            if line_str:
                records.append(json.loads(line_str))
    return records


def append_jsonl_file(file_path: str, record: Dict[str, Any]) -> None:
    """Appends a single JSON record as a line to a .jsonl file."""
    os.makedirs(os.path.dirname(file_path), exist_ok=True)
    with open(file_path, "a", encoding="utf-8") as f:
        f.write(json.dumps(record, ensure_ascii=False) + "\n")


def load_baseline(base_dir: str) -> BaselineDNA:
    """Loads baseline DNA from .design/design-dna.json."""
    design_dir = get_design_path(base_dir)
    baseline_path = os.path.join(design_dir, BASELINE_FILE)
    data = read_json_file(baseline_path)
    return BaselineDNA.from_dict(data)


def save_baseline(base_dir: str, baseline: BaselineDNA) -> str:
    """Saves baseline DNA to .design/design-dna.json."""
    design_dir = ensure_design_dir(base_dir)
    baseline_path = os.path.join(design_dir, BASELINE_FILE)
    write_json_file(baseline_path, baseline.to_dict())
    return baseline_path


def load_feedback_events(base_dir: str) -> List[FeedbackEvent]:
    """Loads feedback events from .design/feedback-events.jsonl."""
    design_dir = get_design_path(base_dir)
    path = os.path.join(design_dir, FEEDBACK_FILE)
    raw = read_jsonl_file(path)
    return [FeedbackEvent.from_dict(r) for r in raw]


def append_feedback_event(base_dir: str, event: FeedbackEvent) -> None:
    """Appends a feedback event to .design/feedback-events.jsonl."""
    design_dir = ensure_design_dir(base_dir)
    path = os.path.join(design_dir, FEEDBACK_FILE)
    append_jsonl_file(path, event.to_dict())


def load_decisions(base_dir: str) -> List[DecisionRecord]:
    """Loads decisions from .design/decisions.jsonl."""
    design_dir = get_design_path(base_dir)
    path = os.path.join(design_dir, DECISIONS_FILE)
    raw = read_jsonl_file(path)
    return [DecisionRecord.from_dict(r) for r in raw]


def append_decision(base_dir: str, decision: DecisionRecord) -> None:
    """Appends a decision record to .design/decisions.jsonl."""
    design_dir = ensure_design_dir(base_dir)
    path = os.path.join(design_dir, DECISIONS_FILE)
    append_jsonl_file(path, decision.to_dict())


def load_effective(base_dir: str) -> EffectiveDNA:
    """Loads effective DNA from .design/effective-design-dna.json."""
    design_dir = get_design_path(base_dir)
    path = os.path.join(design_dir, EFFECTIVE_FILE)
    data = read_json_file(path)
    return EffectiveDNA.from_dict(data)


def save_effective(base_dir: str, effective: EffectiveDNA) -> str:
    """Saves effective DNA to .design/effective-design-dna.json."""
    design_dir = ensure_design_dir(base_dir)
    path = os.path.join(design_dir, EFFECTIVE_FILE)
    write_json_file(path, effective.to_dict())
    return path


def load_implementation(base_dir: str) -> ImplementationMapping:
    """Loads implementation mapping from .design/implementation.json."""
    design_dir = get_design_path(base_dir)
    path = os.path.join(design_dir, IMPLEMENTATION_FILE)
    data = read_json_file(path)
    return ImplementationMapping.from_dict(data)


def save_implementation(base_dir: str, mapping: ImplementationMapping) -> str:
    """Saves implementation mapping to .design/implementation.json."""
    design_dir = ensure_design_dir(base_dir)
    path = os.path.join(design_dir, IMPLEMENTATION_FILE)
    write_json_file(path, mapping.to_dict())
    return path
