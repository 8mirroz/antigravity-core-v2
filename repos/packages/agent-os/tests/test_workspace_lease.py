from __future__ import annotations

import os
import subprocess
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[4]
SRC = ROOT / "repos/packages/agent-os/src"
if str(SRC) not in os.sys.path:
    os.sys.path.insert(0, str(SRC))

from agent_os.swarm.lease_manager import ApplyStatus, LeaseStatus, WorktreeLeaseManager


class TestWorktreeLeaseManager(unittest.TestCase):
    def setUp(self) -> None:
        self.td = tempfile.TemporaryDirectory()
        self.repo = Path(self.td.name)
        subprocess.run(["git", "init", "-q", str(self.repo)], check=True)
        subprocess.run(["git", "-C", str(self.repo), "config", "user.email", "tests@example.invalid"], check=True)
        subprocess.run(["git", "-C", str(self.repo), "config", "user.name", "Tests"], check=True)
        (self.repo / "README.md").write_text("initial commit\n", encoding="utf-8")
        subprocess.run(["git", "-C", str(self.repo), "add", "README.md"], check=True)
        subprocess.run(["git", "-C", str(self.repo), "commit", "-qm", "initial"], check=True)

    def tearDown(self) -> None:
        self.td.cleanup()

    def test_acquire_lease_creates_worktree_and_record(self) -> None:
        mgr = WorktreeLeaseManager(self.repo)
        record = mgr.acquire_lease(child_id="child-101", parent_run_id="parent-001", ttl_seconds=600)

        self.assertEqual(record.child_task_id, "child-101")
        self.assertEqual(record.parent_run_id, "parent-001")
        self.assertEqual(record.status, LeaseStatus.ACTIVE.value)
        self.assertTrue(Path(record.workspace_path).is_dir())
        self.assertIsNotNone(record.fence_token)

    def test_heartbeat_and_extend_update_lease(self) -> None:
        mgr = WorktreeLeaseManager(self.repo)
        record = mgr.acquire_lease(child_id="child-102", parent_run_id="parent-001", ttl_seconds=600)

        # Valid heartbeat
        hb_ok = mgr.heartbeat(record.lease_id, record.fence_token)
        self.assertTrue(hb_ok)

        # Invalid fence token heartbeat
        hb_invalid = mgr.heartbeat(record.lease_id, "wrong-token")
        self.assertFalse(hb_invalid)

        # Extend lease
        ext_ok = mgr.extend(record.lease_id, extra_seconds=1200)
        self.assertTrue(ext_ok)

    def test_prepare_and_commit_apply_flow(self) -> None:
        mgr = WorktreeLeaseManager(self.repo)
        record = mgr.acquire_lease(child_id="child-103", parent_run_id="parent-001")

        # Make edits in worktree
        ws = Path(record.workspace_path)
        (ws / "new_file.txt").write_text("sample edit\n", encoding="utf-8")

        # Prepare apply
        ok_prep, msg_prep = mgr.prepare_apply(record.lease_id, record.fence_token)
        self.assertTrue(ok_prep)
        self.assertIn("has_changes=True", msg_prep)

        # Commit apply
        ok_commit, msg_commit = mgr.commit_apply(record.lease_id, record.fence_token)
        self.assertTrue(ok_commit)
        self.assertIn("committed successfully", msg_commit)

        updated = mgr.inspect(record.lease_id)
        self.assertEqual(updated["status"], LeaseStatus.APPLIED.value)
        self.assertEqual(updated["apply_status"], ApplyStatus.COMMITTED.value)

    def test_discard_removes_worktree(self) -> None:
        mgr = WorktreeLeaseManager(self.repo)
        record = mgr.acquire_lease(child_id="child-104", parent_run_id="parent-001")
        ws = Path(record.workspace_path)
        self.assertTrue(ws.exists())

        ok_discard = mgr.discard(record.lease_id)
        self.assertTrue(ok_discard)
        self.assertFalse(ws.exists())

        updated = mgr.inspect(record.lease_id)
        self.assertEqual(updated["status"], LeaseStatus.DISCARDED.value)

    def test_gc_cleans_expired_leases(self) -> None:
        mgr = WorktreeLeaseManager(self.repo)
        record = mgr.acquire_lease(child_id="child-105", parent_run_id="parent-001", ttl_seconds=-10)

        removed = mgr.gc(dry_run=False, expired_only=True)
        self.assertEqual(len(removed), 1)
        self.assertEqual(removed[0]["lease_id"], record.lease_id)

        updated = mgr.inspect(record.lease_id)
        self.assertEqual(updated["status"], LeaseStatus.CLEANED.value)


if __name__ == "__main__":
    unittest.main()
