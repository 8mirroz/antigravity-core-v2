from __future__ import annotations

import os
import tempfile
import unittest
from io import StringIO
from pathlib import Path
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[4]
SRC = ROOT / "repos/packages/agent-os/src"
if str(SRC) not in os.sys.path:
    os.sys.path.insert(0, str(SRC))

from agent_os.security_mesh import SecurityMesh, SecurityMeshPolicyError, main
from agent_os.approval_engine import ApprovalEngine


class TestSecurityMesh(unittest.TestCase):
    def setUp(self) -> None:
        self.tempdir = tempfile.TemporaryDirectory()
        self.trace_env = patch.dict(
            os.environ,
            {"AGENT_OS_TRACE_FILE": str(Path(self.tempdir.name) / "security-mesh-trace.jsonl")},
        )
        self.trace_env.start()
        self.mesh = SecurityMesh(
            ROOT,
            approval_engine=ApprovalEngine(ROOT, storage_path=Path(self.tempdir.name) / "approvals.json"),
        )

    def tearDown(self) -> None:
        self.trace_env.stop()
        self.tempdir.cleanup()

    def test_static_pr_plan_is_autonomous_and_scoped(self) -> None:
        plan = self.mesh.plan(target_id="antigravity-core", phase="static_pr")

        self.assertEqual(plan["authorization_required"], False)
        self.assertEqual([step["scanner_id"] for step in plan["steps"]], [
            "gitleaks",
            "semgrep",
            "osv-scanner",
            "trivy",
        ])
        self.assertEqual(plan["target"]["source_roots"], ["configs", "repos/packages/agent-os"])

    def test_dynamic_scan_requires_approval_ticket(self) -> None:
        with self.assertRaisesRegex(SecurityMeshPolicyError, "approval ticket"):
            self.mesh.plan(target_id="antigravity-core", phase="staging_api")

        ticket = self.mesh.approval_engine.create_ticket(
            action_type="security_scan",
            risk_class="external",
            summary="Authorize staging_api for antigravity-core",
            run_id="security-run-1",
            runtime_provider="agent_os_python",
            persona_id="security",
            approval_policy="operator-standard",
            proposal={"target_id": "antigravity-core", "phase": "staging_api"},
        )
        self.mesh.approval_engine.resolve(ticket.id, resolution="approve")
        plan = self.mesh.plan(
            target_id="antigravity-core",
            phase="staging_api",
            approval_ticket_id=ticket.id,
        )
        self.assertEqual([step["scanner_id"] for step in plan["steps"]], ["nuclei"])

    def test_unknown_target_is_rejected(self) -> None:
        with self.assertRaisesRegex(SecurityMeshPolicyError, "Unknown security target"):
            self.mesh.plan(target_id="outside-workspace", phase="static_pr")

    def test_cli_prints_machine_readable_plan(self) -> None:
        stdout = StringIO()
        with patch("sys.stdout", stdout):
            result = main(["plan", "--target", "antigravity-core", "--phase", "static_pr"])
        self.assertEqual(result, 0)
        self.assertIn('"scanner_id": "gitleaks"', stdout.getvalue())


if __name__ == "__main__":
    unittest.main()
