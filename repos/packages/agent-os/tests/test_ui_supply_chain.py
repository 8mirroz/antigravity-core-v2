from __future__ import annotations

import json
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[4]
SRC = ROOT / "repos/packages/agent-os/src"
if str(SRC) not in sys.path:
    sys.path.insert(0, str(SRC))

from agent_os.ui_supply_chain import validate_ui_supply_chain


class UISupplyChainTests(unittest.TestCase):
    def test_canonical_contract_is_valid(self) -> None:
        report = validate_ui_supply_chain(ROOT)
        self.assertTrue(report["valid"], report["errors"])

    def test_rejects_approved_component_without_human_approval(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            source = ROOT / "configs"
            (root / "configs").mkdir()
            for relative in (
                "policies/ui-supply-chain.yaml",
                "policies/component-license-policy.yaml",
                "policies/external-provider-policy.yaml",
                "schemas/ui-component-manifest.schema.json",
                "schemas/app-spec-ui.schema.json",
                "schemas/ui-visual-review.schema.json",
                "registry/ui/sources.yaml",
                "registry/ui/components.yaml",
            ):
                destination = root / "configs" / relative
                destination.parent.mkdir(parents=True, exist_ok=True)
                destination.write_bytes((source / relative).read_bytes())
            manifest = root / "repos/packages/ui-registry/manifests/status-badge.json"
            manifest.parent.mkdir(parents=True)
            payload = json.loads((ROOT / "repos/packages/ui-registry/manifests/status-badge.json").read_text())
            payload["status"] = "APPROVED"
            payload.pop("human_approval")
            manifest.write_text(json.dumps(payload), encoding="utf-8")
            report = validate_ui_supply_chain(root)
            self.assertFalse(report["valid"])
            self.assertTrue(any("human_approval" in item for item in report["errors"]))

    def test_rejects_short_hash(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            source = ROOT / "configs"
            (root / "configs").mkdir()
            for relative in (
                "policies/ui-supply-chain.yaml",
                "policies/component-license-policy.yaml",
                "policies/external-provider-policy.yaml",
                "schemas/ui-component-manifest.schema.json",
                "schemas/app-spec-ui.schema.json",
                "schemas/ui-visual-review.schema.json",
                "registry/ui/sources.yaml",
                "registry/ui/components.yaml",
            ):
                destination = root / "configs" / relative
                destination.parent.mkdir(parents=True, exist_ok=True)
                destination.write_bytes((source / relative).read_bytes())
            manifest = root / "repos/packages/ui-registry/manifests/status-badge.json"
            manifest.parent.mkdir(parents=True)
            payload = json.loads((ROOT / "repos/packages/ui-registry/manifests/status-badge.json").read_text())
            payload["component_id"] = "watermelon-status-badge"
            payload["source_registry"] = "watermelon-ui"
            payload["status"] = "REVIEWED"
            payload.pop("human_approval")
            payload["provenance"]["content_sha256"] = "sha256:deadbeef"
            manifest.write_text(json.dumps(payload), encoding="utf-8")
            report = validate_ui_supply_chain(root)
            self.assertFalse(report["valid"])
            self.assertTrue(any("content_sha256" in item for item in report["errors"]))
