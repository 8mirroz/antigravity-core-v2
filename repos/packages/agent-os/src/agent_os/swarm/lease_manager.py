from __future__ import annotations

import json
import os
import subprocess
from dataclasses import asdict, dataclass
from datetime import datetime, timedelta, timezone
try:
    from enum import StrEnum
except ImportError:
    from enum import Enum
    class StrEnum(str, Enum):
        pass
from pathlib import Path

from typing import Any
from uuid import uuid4


class LeaseStatus(StrEnum):
    ACTIVE = "active"
    REVIEW_PENDING = "review_pending"
    APPLYING = "applying"
    APPLIED = "applied"
    CONFLICTED = "conflicted"
    DISCARDED = "discarded"
    EXPIRED = "expired"
    ORPHANED = "orphaned"
    CLEANED = "cleaned"


class ApplyStatus(StrEnum):
    NONE = "none"
    PREPARED = "prepared"
    COMMITTED = "committed"
    FAILED = "failed"
    ROLLED_BACK = "rolled_back"


@dataclass
class WorktreeLeaseRecord:
    lease_id: str
    parent_run_id: str
    child_task_id: str
    workspace_path: str
    base_branch: str
    base_sha: str
    fence_token: str
    created_at: str
    heartbeat_at: str
    expires_at: str
    ttl_seconds: int
    status: str
    apply_status: str
    child_branch: str | None = None

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


class WorktreeLeaseStore:
    """JSON-backed persistent store for Worktree Leases."""

    def __init__(self, repo_root: Path) -> None:
        self.repo_root = Path(repo_root)
        self.path = self.repo_root / ".agent/runtime/worktree-leases.json"

    def load(self) -> dict[str, Any]:
        if not self.path.exists():
            return {"leases": {}}
        try:
            payload = json.loads(self.path.read_text(encoding="utf-8"))
            if isinstance(payload, dict) and isinstance(payload.get("leases"), dict):
                return payload
        except (OSError, json.JSONDecodeError):
            pass
        return {"leases": {}}

    def get(self, lease_id: str) -> dict[str, Any] | None:
        leases = self.load().get("leases", {})
        item = leases.get(lease_id)
        return dict(item) if isinstance(item, dict) else None

    def save(self, lease_id: str, record: dict[str, Any]) -> None:
        state = self.load()
        state["leases"][lease_id] = record
        self.path.parent.mkdir(parents=True, exist_ok=True)
        temp = self.path.with_suffix(".tmp")
        temp.write_text(json.dumps(state, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        temp.replace(self.path)

    def delete(self, lease_id: str) -> None:
        state = self.load()
        if lease_id in state["leases"]:
            del state["leases"][lease_id]
            self.path.parent.mkdir(parents=True, exist_ok=True)
            temp = self.path.with_suffix(".tmp")
            temp.write_text(json.dumps(state, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
            temp.replace(self.path)


class WorktreeLeaseManager:
    """Lifecycle manager for Git Worktree leases with ownership fencing, heartbeat & expiry."""

    def __init__(self, repo_root: Path, default_ttl_seconds: int = 3600) -> None:
        self.repo_root = Path(repo_root)
        self.store = WorktreeLeaseStore(self.repo_root)
        self.default_ttl = default_ttl_seconds

    @staticmethod
    def _now() -> datetime:
        return datetime.now(timezone.utc)

    @staticmethod
    def _format_time(dt: datetime) -> str:
        return dt.isoformat()

    @staticmethod
    def _parse_time(iso: str) -> datetime:
        try:
            return datetime.fromisoformat(iso)
        except Exception:
            return datetime.now(timezone.utc)

    def _resolve_base_sha(self) -> str:
        res = subprocess.run(
            ["git", "-C", str(self.repo_root), "rev-parse", "HEAD"],
            capture_output=True,
            text=True,
            check=False,
        )
        return res.stdout.strip() if res.returncode == 0 else "unknown"

    def acquire_lease(
        self,
        child_id: str,
        parent_run_id: str,
        *,
        ttl_seconds: int | None = None,
    ) -> WorktreeLeaseRecord:
        ttl = ttl_seconds or self.default_ttl
        lease_id = f"lease:{child_id}"
        existing = self.store.get(lease_id)
        now = self._now()

        if existing:
            workspace_path = existing.get("workspace_path")
            if workspace_path and Path(workspace_path).exists() and existing.get("status") in {LeaseStatus.ACTIVE.value, LeaseStatus.REVIEW_PENDING.value}:
                new_exp = now + timedelta(seconds=ttl)
                existing["heartbeat_at"] = self._format_time(now)
                existing["expires_at"] = self._format_time(new_exp)
                self.store.save(lease_id, existing)
                return WorktreeLeaseRecord(**existing)

        # Check git worktree capability
        check = subprocess.run(
            ["git", "-C", str(self.repo_root), "rev-parse", "--is-inside-work-tree"],
            capture_output=True,
            text=True,
            check=False,
        )
        if check.returncode != 0 or check.stdout.strip() != "true":
            raise RuntimeError("Repository is not inside a valid git worktree")

        target = self.repo_root / ".agent/runtime/worktrees" / child_id
        if not target.exists():
            target.parent.mkdir(parents=True, exist_ok=True)
            res = subprocess.run(
                ["git", "-C", str(self.repo_root), "worktree", "add", "--detach", str(target), "HEAD"],
                capture_output=True,
                text=True,
                check=False,
            )
            if res.returncode != 0:
                raise RuntimeError((res.stderr or res.stdout or "git worktree add failed").strip())

        base_sha = self._resolve_base_sha()
        fence_token = str(uuid4())
        expires_at = now + timedelta(seconds=ttl)

        record = WorktreeLeaseRecord(
            lease_id=lease_id,
            parent_run_id=parent_run_id,
            child_task_id=child_id,
            workspace_path=str(target),
            base_branch="HEAD",
            base_sha=base_sha,
            fence_token=fence_token,
            created_at=self._format_time(now),
            heartbeat_at=self._format_time(now),
            expires_at=self._format_time(expires_at),
            ttl_seconds=ttl,
            status=LeaseStatus.ACTIVE.value,
            apply_status=ApplyStatus.NONE.value,
        )
        self.store.save(lease_id, record.to_dict())
        return record

    def heartbeat(self, lease_id: str, fence_token: str) -> bool:
        record = self.store.get(lease_id)
        if not record or record.get("fence_token") != fence_token:
            return False
        if record.get("status") not in {LeaseStatus.ACTIVE.value, LeaseStatus.REVIEW_PENDING.value}:
            return False
        now = self._now()
        ttl = int(record.get("ttl_seconds", self.default_ttl))
        record["heartbeat_at"] = self._format_time(now)
        record["expires_at"] = self._format_time(now + timedelta(seconds=ttl))
        self.store.save(lease_id, record)
        return True

    def extend(self, lease_id: str, extra_seconds: int = 1800) -> bool:
        record = self.store.get(lease_id)
        if not record:
            return False
        exp = self._parse_time(str(record.get("expires_at")))
        new_exp = exp + timedelta(seconds=extra_seconds)
        record["expires_at"] = self._format_time(new_exp)
        record["ttl_seconds"] = int(record.get("ttl_seconds", 3600)) + extra_seconds
        self.store.save(lease_id, record)
        return True

    def prepare_apply(self, lease_id: str, fence_token: str) -> tuple[bool, str]:
        record = self.store.get(lease_id)
        if not record or record.get("fence_token") != fence_token:
            return False, "Invalid fence_token or lease_id"
        ws = Path(record.get("workspace_path", ""))
        if not ws.exists():
            record["status"] = LeaseStatus.ORPHANED.value
            self.store.save(lease_id, record)
            return False, "Workspace path does not exist on disk"

        status_res = subprocess.run(
            ["git", "-C", str(ws), "status", "--porcelain"],
            capture_output=True,
            text=True,
            check=False,
        )
        dirty = bool(status_res.stdout.strip())
        record["status"] = LeaseStatus.REVIEW_PENDING.value
        record["apply_status"] = ApplyStatus.PREPARED.value
        self.store.save(lease_id, record)
        return True, f"Candidate prepared (has_changes={dirty})"

    def commit_apply(self, lease_id: str, fence_token: str) -> tuple[bool, str]:
        record = self.store.get(lease_id)
        if not record or record.get("fence_token") != fence_token:
            return False, "Invalid fence_token or lease_id"
        ws = Path(record.get("workspace_path", ""))
        if not ws.exists():
            return False, "Workspace directory missing"

        subprocess.run(["git", "-C", str(ws), "add", "-A"], check=False)
        commit_res = subprocess.run(
            ["git", "-C", str(ws), "commit", "-m", f"agent-os: child commit for {record.get('child_task_id')}"],
            capture_output=True,
            text=True,
            check=False,
        )
        if commit_res.returncode != 0 and "nothing to commit" not in commit_res.stdout:
            record["apply_status"] = ApplyStatus.FAILED.value
            self.store.save(lease_id, record)
            return False, f"Git commit failed: {commit_res.stderr.strip()}"

        record["status"] = LeaseStatus.APPLIED.value
        record["apply_status"] = ApplyStatus.COMMITTED.value
        self.store.save(lease_id, record)
        return True, "Workspace changes committed successfully"

    def discard(self, lease_id: str) -> bool:
        record = self.store.get(lease_id)
        if not record:
            return False
        ws_path = Path(record.get("workspace_path", ""))
        if ws_path.exists():
            subprocess.run(
                ["git", "-C", str(self.repo_root), "worktree", "remove", "--force", str(ws_path)],
                capture_output=True,
                check=False,
            )
        record["status"] = LeaseStatus.DISCARDED.value
        self.store.save(lease_id, record)
        return True

    def gc(self, *, dry_run: bool = False, expired_only: bool = True) -> list[dict[str, Any]]:
        state = self.store.load()
        now = self._now()
        removed: list[dict[str, Any]] = []

        for lease_id, record in list(state.get("leases", {}).items()):
            status = str(record.get("status"))
            expires_at = self._parse_time(str(record.get("expires_at")))
            is_expired = now > expires_at
            ws_path = Path(record.get("workspace_path", ""))

            should_remove = False
            if is_expired:
                should_remove = True
                reason = "expired"
            elif not expired_only and status in {LeaseStatus.DISCARDED.value, LeaseStatus.APPLIED.value, LeaseStatus.CLEANED.value}:
                should_remove = True
                reason = f"status_{status}"
            elif not ws_path.exists() and status == LeaseStatus.ACTIVE.value:
                should_remove = True
                reason = "missing_dir"

            if should_remove:
                info = {"lease_id": lease_id, "workspace_path": str(ws_path), "reason": reason}
                removed.append(info)
                if not dry_run:
                    if ws_path.exists():
                        subprocess.run(
                            ["git", "-C", str(self.repo_root), "worktree", "remove", "--force", str(ws_path)],
                            capture_output=True,
                            check=False,
                        )
                    record["status"] = LeaseStatus.CLEANED.value
                    self.store.save(lease_id, record)

        return removed

    def list_leases(self, status: str | None = None) -> list[dict[str, Any]]:
        leases = self.store.load().get("leases", {})
        out: list[dict[str, Any]] = []
        for row in leases.values():
            if isinstance(row, dict):
                if status is None or row.get("status") == status:
                    out.append(row)
        return out

    def inspect(self, lease_id: str) -> dict[str, Any] | None:
        return self.store.get(lease_id)
