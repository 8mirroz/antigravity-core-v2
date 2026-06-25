from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT / "scripts") not in sys.path:
    sys.path.insert(0, str(ROOT / "scripts"))

from validation.check_workflow_integrity import check_workflow_integrity


def test_workflow_integrity_accepts_matching_source_and_projection(tmp_path: Path):
    (tmp_path / ".agent" / "workflows").mkdir(parents=True)
    (tmp_path / ".agents" / "workflows").mkdir(parents=True)
    (tmp_path / ".agent" / "workflows" / "genesis.md").write_text("# genesis\n", encoding="utf-8")
    (tmp_path / ".agents" / "workflows" / "genesis.md").write_text("# genesis\n", encoding="utf-8")

    result = check_workflow_integrity(tmp_path)

    assert result["ok"] is True
    assert ".agent/workflows/genesis.md" in result["actual_workflow_files"]
    assert ".agents/workflows/genesis.md" in result["projection_files"]


def test_workflow_integrity_detects_projection_drift(tmp_path: Path):
    (tmp_path / ".agent" / "workflows").mkdir(parents=True)
    (tmp_path / ".agents" / "workflows").mkdir(parents=True)
    (tmp_path / ".agent" / "workflows" / "genesis.md").write_text("# genesis\n", encoding="utf-8")
    (tmp_path / ".agents" / "workflows" / "genesis.md").write_text("# drifted genesis\n", encoding="utf-8")

    result = check_workflow_integrity(tmp_path)

    assert result["ok"] is False
    assert any(item.get("reason") == "projection_content_drift" for item in result["missing_workflows"])
