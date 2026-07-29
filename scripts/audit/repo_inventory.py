#!/usr/bin/env python3
"""
Antigravity Core — Repo Inventory Scanner
Скрипт строит runtime-first inventory artifact и compatibility snapshot.
"""
from __future__ import annotations

import json
import os
from pathlib import Path

import yaml

SCRIPT_ROOT = Path(__file__).resolve().parents[1]
if str(SCRIPT_ROOT) not in os.sys.path:
    os.sys.path.insert(0, str(SCRIPT_ROOT))

from _repo import detect_repo_root

WORKSPACE_ROOT = detect_repo_root(Path(__file__))
INVENTORY_MANIFEST = WORKSPACE_ROOT / "configs" / "governance" / "repo_inventory_manifest.yaml"


def _load_manifest():
    with open(INVENTORY_MANIFEST, "r", encoding="utf-8") as f:
        return yaml.safe_load(f) or {}

def scan_repository():
    manifest = _load_manifest()
    # 1. Canonical skill registry; generated .agent mirrors are not inventory input.
    active_skills = WORKSPACE_ROOT / "configs" / "skills" / "ACTIVE_SKILLS.md"
    skills = []
    for raw_line in active_skills.read_text(encoding="utf-8").splitlines():
        line = raw_line.strip()
        if not line.startswith("- `configs/skills/"):
            continue
        source = line.split("`", 2)[1]
        skills.append(Path(source).name)
    skills = sorted(set(skills))

    # 2. Сканирование Workflows (.agent/workflows)
    workflows_dir = WORKSPACE_ROOT / ".agent" / "workflows"
    workflows = []
    if workflows_dir.exists():
        for entry in os.listdir(workflows_dir):
            entry_path = workflows_dir / entry
            if entry_path.is_file() and entry.endswith('.md') and not entry.startswith('.'):
                # Извлекаем имя без расширения
                workflows.append(os.path.splitext(entry)[0])
    workflows.sort()

    # 3. Сканирование контрактов ролей (configs/orchestrator/role_contracts)
    roles_dir = WORKSPACE_ROOT / "configs" / "orchestrator" / "role_contracts"
    role_contracts = []
    if roles_dir.exists():
        for entry in os.listdir(roles_dir):
            entry_path = roles_dir / entry
            if entry_path.is_file() and (entry.endswith('.yaml') or entry.endswith('.yml')) and not entry.startswith('.'):
                role_contracts.append(os.path.splitext(entry)[0])
    role_contracts.sort()

    # 4. Сканирование ADR (docs/adr)
    adr_dir = WORKSPACE_ROOT / "docs" / "adr"
    adrs = []
    if adr_dir.exists():
        for entry in os.listdir(adr_dir):
            entry_path = adr_dir / entry
            if entry_path.is_file() and entry.startswith('adr-') and entry.endswith('.md'):
                adrs.append(entry)
    adrs.sort()

    top_level = []
    for name, meta in sorted((manifest.get("top_level") or {}).items()):
        path = WORKSPACE_ROOT / name
        top_level.append({
            "path": name,
            "exists": path.exists(),
            "class": meta.get("class"),
            "owner": meta.get("owner"),
            "validate_in_core": bool(meta.get("validate_in_core")),
            "update_policy": meta.get("update_policy"),
        })

    major_subtrees = []
    for entry in manifest.get("major_subtrees", []):
        path = WORKSPACE_ROOT / entry["path"]
        major_subtrees.append({
            "path": entry["path"],
            "exists": path.exists(),
            "decision": entry.get("decision"),
            "class": entry.get("class"),
            "owner": entry.get("owner"),
            "validate_in_core": bool(entry.get("validate_in_core")),
            "update_policy": entry.get("update_policy"),
        })

    snapshot = {
        "manifest_version": manifest.get("version"),
        "canon": manifest.get("canon"),
        "skills_count": len(skills),
        "skills": skills,
        "workflows_count": len(workflows),
        "workflows": workflows,
        "role_contracts_count": len(role_contracts),
        "role_contracts": role_contracts,
        "adr_count": len(adrs),
        "adrs": adrs,
        "top_level": top_level,
        "major_subtrees": major_subtrees,
    }
    
    return snapshot

def write_reports(snapshot):
    reports_dir = WORKSPACE_ROOT / "docs" / "reports"
    reports_dir.mkdir(parents=True, exist_ok=True)
    stable_dir = WORKSPACE_ROOT / "reports" / "repo-inventory"
    stable_dir.mkdir(parents=True, exist_ok=True)

    # 1. Запись JSON снимка
    json_path = reports_dir / "repo_state_snapshot.json"
    with open(json_path, 'w', encoding='utf-8') as f:
        json.dump(snapshot, f, ensure_ascii=False, indent=2)
    print(f"✅ Успешно записан JSON снимок: {json_path}")

    stable_json_path = stable_dir / "latest.json"
    with open(stable_json_path, 'w', encoding='utf-8') as f:
        json.dump(snapshot, f, ensure_ascii=False, indent=2)
    print(f"✅ Успешно записан stable inventory artifact: {stable_json_path}")

    # 2. Запись Markdown отчета
    md_path = reports_dir / "repo_state_snapshot.md"
    with open(md_path, 'w', encoding='utf-8') as f:
        f.write("# 📊 Снимок Состояния Репозитория (Repo Inventory Snapshot)\n\n")
        f.write("**Source:** canonical inventory manifest and active-skill registry\n\n")
        f.write(f"**Manifest version:** `{snapshot['manifest_version']}`\n")
        f.write(f"**Canon:** `{snapshot['canon']}`\n\n")
        f.write("## 📈 Статистика\n\n")
        f.write("| Метрика | Значение |\n")
        f.write("| :--- | :--- |\n")
        f.write(f"| **Количество Skills** | {snapshot['skills_count']} |\n")
        f.write(f"| **Количество Workflows** | {snapshot['workflows_count']} |\n")
        f.write(f"| **Количество Ролей** | {snapshot['role_contracts_count']} |\n")
        f.write(f"| **Количество ADR** | {snapshot['adr_count']} |\n\n")

        f.write("## 🧠 Список Навыков (Skills)\n")
        for skill in snapshot['skills']:
            f.write(f"- `{skill}`\n")
        f.write("\n")

        f.write("## ⚙️ Список Воркфлоу (Workflows)\n")
        for wf in snapshot['workflows']:
            f.write(f"- `{wf}`\n")
        f.write("\n")

        f.write("## 👤 Роли Агентов (Role Contracts)\n")
        for role in snapshot['role_contracts']:
            f.write(f"- `{role}`\n")
        f.write("\n")

        f.write("## 📝 Architectural Decision Records (ADRs)\n")
        for adr in snapshot['adrs']:
            f.write(f"- [{adr}](file:///Users/user/antigravity-core/docs/adr/{adr})\n")
        f.write("\n## 🧭 Top-Level Lifecycle Classes\n\n")
        f.write("| Path | Class | Validate In Core | Policy |\n")
        f.write("| :--- | :--- | :---: | :--- |\n")
        for row in snapshot["top_level"]:
            f.write(f"| `{row['path']}` | `{row['class']}` | `{row['validate_in_core']}` | `{row['update_policy']}` |\n")
            
    print(f"✅ Успешно записан Markdown отчет: {md_path}")

if __name__ == "__main__":
    snap = scan_repository()
    write_reports(snap)
