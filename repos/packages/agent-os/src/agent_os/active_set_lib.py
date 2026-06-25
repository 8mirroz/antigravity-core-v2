from __future__ import annotations

import hashlib
import json
import os
import re
import shutil
import sys
from dataclasses import dataclass
from datetime import datetime, timezone
from pathlib import Path
from typing import Iterable

SCRIPT_DIR = Path(__file__).resolve().parent
SRC_DIR = SCRIPT_DIR.parent / "src"
if str(SRC_DIR) not in sys.path:
    sys.path.insert(0, str(SRC_DIR))

from agent_os.plugin_contracts import validate_plugin_manifest_file


@dataclass(frozen=True)
class SkillSpec:
    name: str
    source_dir: Path


def _sha256_bytes(data: bytes) -> str:
    h = hashlib.sha256()
    h.update(data)
    return h.hexdigest()


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()


def sha256_tree(root: Path) -> str:
    """
    Deterministic tree hash for a directory.

    Includes: relative path + file content hash for all regular files.
    Excludes: __pycache__/ and *.pyc
    """
    root = root.resolve()
    entries: list[tuple[str, str]] = []
    for p in sorted(root.rglob("*")):
        if p.is_dir():
            continue
        rel = p.relative_to(root).as_posix()
        if rel.startswith("__pycache__/") or rel.endswith(".pyc"):
            continue
        entries.append((rel, sha256_file(p)))

    payload = json.dumps(entries, separators=(",", ":"), ensure_ascii=False).encode("utf-8")
    return _sha256_bytes(payload)


def get_source_priority(source_path: str) -> int:
    normalized = source_path.replace("\\", "/")
    if "configs/skills/agent-skills/" in normalized:
        return 30
    elif "configs/skills/superpowers/" in normalized:
        return 20
    elif "configs/skills/zera-" in normalized:
        return 10
    return 5


def parse_active_skills_md(md_path: Path) -> list[SkillSpec]:
    """
    Parse `configs/skills/ACTIVE_SKILLS.md`.

    Accepted lines:
    - `- `configs/skills/foo``
    - `- configs/skills/foo`
    """
    md_path = md_path.resolve()
    repo_root = md_path.parents[2]
    text = md_path.read_text(encoding="utf-8")
    specs: list[SkillSpec] = []
    for raw_line in text.splitlines():
        line = raw_line.strip()
        if not line.startswith("-"):
            continue

        m = re.search(r"`([^`]+)`", line)
        value = (m.group(1) if m else line.lstrip("-").strip()).strip()
        if not value or value.startswith("#"):
            continue

        source_dir = (repo_root / value).resolve() if not value.startswith("/") else Path(value)
        name = Path(value).name
        specs.append(SkillSpec(name=name, source_dir=source_dir))

    # Priority-based resolution
    by_name: dict[str, list[tuple[SkillSpec, int, str]]] = {}
    for s in specs:
        rel_path = os.path.relpath(s.source_dir, repo_root)
        priority = get_source_priority(rel_path)
        by_name.setdefault(s.name, []).append((s, priority, rel_path))

    out: list[SkillSpec] = []
    seen_names = set()
    for s in specs:
        if s.name in seen_names:
            continue
        seen_names.add(s.name)
        
        candidates = by_name[s.name]
        if len(candidates) > 1:
            candidates.sort(key=lambda x: x[1], reverse=True)
            winner, win_priority, win_path = candidates[0]
            for cand, cand_priority, cand_path in candidates[1:]:
                print(
                    f"WARNING: duplicate skill name \"{s.name}\".\n"
                    f"  Using: {win_path} (priority {win_priority})\n"
                    f"  Ignored: {cand_path} (priority {cand_priority})\n"
                    f"  Reason: higher priority source wins.",
                    file=sys.stderr
                )
            out.append(winner)
        else:
            out.append(candidates[0][0])
    return out


def ensure_skill_dir_valid(skill_dir: Path) -> None:
    if not skill_dir.exists() or not skill_dir.is_dir():
        raise FileNotFoundError(f"Skill directory not found: {skill_dir}")
    if not (skill_dir / "SKILL.md").exists():
        raise FileNotFoundError(f"Missing SKILL.md in: {skill_dir}")


def safe_rmtree_children(dir_path: Path, keep: Iterable[str] = (".gitkeep",)) -> None:
    if not dir_path.exists():
        return
    keep_set = set(keep)
    for child in dir_path.iterdir():
        if child.name in keep_set:
            continue
        if child.is_dir():
            shutil.rmtree(child)
        else:
            child.unlink()


def publish_active_set(
    *,
    repo_root: Path,
    active_md: Path,
    dest_dir: Path,
    dry_run: bool = False,
) -> dict:
    import time
    import yaml
    repo_root = repo_root.resolve()
    active_md = active_md.resolve()
    dest_dir = dest_dir.resolve()
    lock_path = repo_root / "configs/skills/skills_manifest.lock"
    
    specs = parse_active_skills_md(active_md)
    if not specs:
        raise ValueError(f"No skills found in: {active_md}")

    if dry_run:
        print(f"[DRY-RUN] Would publish {len(specs)} skills to {dest_dir}")
        published = []
        for spec in specs:
            ensure_skill_dir_valid(spec.source_dir)
            rel_src = os.path.relpath(spec.source_dir, repo_root)
            priority = get_source_priority(rel_src)
            sha256 = sha256_tree(spec.source_dir)
            published_row = {
                "name": spec.name,
                "source": rel_src,
                "dest": os.path.relpath(dest_dir / spec.name, repo_root),
                "sha256_tree": sha256,
                "priority": priority,
                "version": "addy-agent-skills-2026-06-24" if "agent-skills" in rel_src else "local"
            }
            published.append(published_row)
            print(f"[DRY-RUN] Would copy {rel_src} -> .agent/skills/{spec.name} (SHA256: {sha256[:8]}...)")
        
        manifest = {
            "version": "agent-os-v2",
            "generated_at": datetime.now(tz=timezone.utc).isoformat(),
            "active_skills_md": os.path.relpath(active_md, repo_root),
            "skills": published,
        }
        return manifest

    backup_dir = dest_dir.parent / f"skills.backup.{int(time.time())}"
    backup_made = False
    if dest_dir.exists():
        try:
            shutil.move(str(dest_dir), str(backup_dir))
            backup_made = True
        except Exception as e:
            print(f"WARNING: Failed to create backup directory: {e}", file=sys.stderr)

    dest_dir.mkdir(parents=True, exist_ok=True)

    try:
        published = []
        for spec in specs:
            ensure_skill_dir_valid(spec.source_dir)
            plugin_metadata = None
            source_plugin_path = spec.source_dir / "plugin.json"
            if source_plugin_path.exists():
                plugin_metadata = validate_plugin_manifest_file(source_plugin_path)
            
            dest_skill_dir = (dest_dir / spec.name).resolve()
            shutil.copytree(spec.source_dir, dest_skill_dir)
            
            rel_src = os.path.relpath(spec.source_dir, repo_root)
            priority = get_source_priority(rel_src)
            version = "addy-agent-skills-2026-06-24" if "agent-skills" in rel_src else "local"
            sha256 = sha256_tree(dest_skill_dir)
            
            published_row = {
                "name": spec.name,
                "source": rel_src,
                "dest": os.path.relpath(dest_skill_dir, repo_root),
                "sha256_tree": sha256,
                "priority": priority,
                "version": version
            }
            if plugin_metadata is not None:
                published_row["plugin"] = {
                    "path": os.path.relpath(dest_skill_dir / "plugin.json", repo_root),
                    **plugin_metadata.to_dict(),
                }
            published.append(published_row)

        manifest = {
            "version": "agent-os-v2",
            "generated_at": datetime.now(tz=timezone.utc).isoformat(),
            "active_skills_md": os.path.relpath(active_md, repo_root),
            "skills": published,
        }
        
        # Write manifest
        (dest_dir / ".active_set_manifest.json").write_text(
            json.dumps(manifest, indent=2, ensure_ascii=False) + "\n",
            encoding="utf-8",
        )
        
        # Write YAML lockfile configs/skills/skills_manifest.lock
        lockfile_data = {
            "version": "agent-os-v2",
            "generated_at": manifest["generated_at"],
            "skills": [
                {
                    "name": s["name"],
                    "source": s["source"],
                    "sha256": s["sha256_tree"],
                    "version": s["version"],
                    "priority": s["priority"]
                } for s in published
            ]
        }
        lock_path.write_text(
            yaml.dump(lockfile_data, sort_keys=False, allow_unicode=True),
            encoding="utf-8"
        )
        
        if backup_made and backup_dir.exists():
            shutil.rmtree(backup_dir)
            
        return manifest

    except Exception as e:
        print(f"ERROR during publish: {e}. Rolling back to backup...", file=sys.stderr)
        if dest_dir.exists():
            shutil.rmtree(dest_dir)
        if backup_made and backup_dir.exists():
            shutil.move(str(backup_dir), str(dest_dir))
        raise e

