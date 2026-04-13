import os
import shutil
import time
import yaml
from pathlib import Path
from datetime import datetime, timedelta

# Configuration
REPO_ROOT = Path(__file__).resolve().parents[2]
VAULT_PATH = Path("~/antigravity-vault").expanduser()
LIFECYCLE_CONFIG = REPO_ROOT / "configs/orchestrator/memory_lifecycle.yaml"
AUDIT_LOG_DIR = REPO_ROOT / ".agent/memory/audit"

def load_config():
    if not LIFECYCLE_CONFIG.exists():
        return None
    with open(LIFECYCLE_CONFIG, 'r') as f:
        return yaml.safe_load(f)

def purge_sessions(config, force=False):
    session_cfg = config.get("retention_policy", {}).get("session", {})
    ttl_hours = session_cfg.get("ttl_hours", 24)
    behavior = session_cfg.get("purge_behavior", "hard_purge")
    
    # Path to sessions
    session_dir = VAULT_PATH / "memory/sessions"
    if not session_dir.exists():
        print(f"Session directory not found: {session_dir}")
        return 0

    now = time.time()
    cutoff = now - (ttl_hours * 3600)
    
    purged_count = 0
    for item in session_dir.iterdir():
        if item.is_file() and item.suffix == ".md":
            mtime = item.stat().st_mtime
            if mtime < cutoff:
                if force:
                    item.unlink()
                    print(f"[PURGED] Session: {item.name}")
                else:
                    print(f"[DRY-RUN] Would purge session: {item.name} (Age: {int((now - mtime)/3600)}h)")
                purged_count += 1
    return purged_count

def archive_projects(config, force=False):
    project_cfg = config.get("retention_policy", {}).get("project", {})
    ttl_days = project_cfg.get("ttl_days", 180)
    behavior = project_cfg.get("purge_behavior", "archive_then_prune")
    
    project_dir = VAULT_PATH / "projects"
    archive_dir = VAULT_PATH / "memory/archive/projects"
    
    if not project_dir.exists():
        print(f"Project directory not found: {project_dir}")
        return 0
    
    if force and not archive_dir.exists():
        archive_dir.mkdir(parents=True, exist_ok=True)

    now = time.time()
    cutoff = now - (ttl_days * 86400)
    
    archived_count = 0
    # Projects are usually directories? Lets check files too.
    for item in project_dir.iterdir():
        if item.name.startswith("."): continue
        
        mtime = item.stat().st_mtime
        if mtime < cutoff:
            if force:
                dest = archive_dir / item.name
                shutil.move(str(item), str(dest))
                print(f"[ARCHIVED] Project: {item.name}")
            else:
                print(f"[DRY-RUN] Would archive project: {item.name} (Age: {int((now - mtime)/86400)} days)")
            archived_count += 1
    return archived_count

def main():
    import argparse
    parser = argparse.ArgumentParser(description="Enforce memory retention policies.")
    parser.add_argument("--force", action="store_true", help="Execute purge/archive actions.")
    args = parser.parse_args()

    config = load_config()
    if not config:
        print("Failed to load memory_lifecycle.yaml")
        return

    print("--- Memory Retention Purge Engine ---")
    session_count = purge_sessions(config, force=args.force)
    project_count = archive_projects(config, force=args.force)
    
    print(f"\nSummary:")
    print(f"  Sessions processed: {session_count}")
    print(f"  Projects processed: {project_count}")
    
    if not args.force:
        print("\n[NOTE] Run with --force to execute changes.")
    else:
        # Log to audit trail
        AUDIT_LOG_DIR.mkdir(parents=True, exist_ok=True)
        log_file = AUDIT_LOG_DIR / f"purge_report_{datetime.now().strftime('%Y%m%d_%H%M%S')}.yaml"
        report = {
            "timestamp": datetime.now().isoformat(),
            "sessions_purged": session_count,
            "projects_archived": project_count,
            "status": "success"
        }
        with open(log_file, 'w') as lf:
            yaml.dump(report, lf)
        print(f"Audit report saved to {log_file}")

if __name__ == "__main__":
    main()
