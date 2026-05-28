#!/usr/bin/env python3
"""
Antigravity Core — Repo Inventory Scanner
Скрипт проводит инвентаризацию репозитория:
- Считает папки навыков в .agent/skills/ (исключая скрытые)
- Считает markdown воркфлоу в .agent/workflows/ (исключая legacy и скрытые)
- Считает контракты ролей в configs/orchestrator/role_contracts/
- Находит все ADR в docs/adr/
Экспортирует результат в JSON и Markdown отчеты в docs/reports/.
"""
import os
import json
from datetime import datetime, timezone

WORKSPACE_ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))

def scan_repository():
    # 1. Сканирование Skills (.agent/skills)
    skills_dir = os.path.join(WORKSPACE_ROOT, ".agent", "skills")
    skills = []
    if os.path.exists(skills_dir):
        for entry in os.listdir(skills_dir):
            entry_path = os.path.join(skills_dir, entry)
            if os.path.isdir(entry_path) and not entry.startswith('.'):
                skills.append(entry)
    skills.sort()

    # 2. Сканирование Workflows (.agent/workflows)
    workflows_dir = os.path.join(WORKSPACE_ROOT, ".agent", "workflows")
    workflows = []
    if os.path.exists(workflows_dir):
        for entry in os.listdir(workflows_dir):
            entry_path = os.path.join(workflows_dir, entry)
            if os.path.isfile(entry_path) and entry.endswith('.md') and not entry.startswith('.'):
                # Извлекаем имя без расширения
                workflows.append(os.path.splitext(entry)[0])
    workflows.sort()

    # 3. Сканирование контрактов ролей (configs/orchestrator/role_contracts)
    roles_dir = os.path.join(WORKSPACE_ROOT, "configs", "orchestrator", "role_contracts")
    role_contracts = []
    if os.path.exists(roles_dir):
        for entry in os.listdir(roles_dir):
            entry_path = os.path.join(roles_dir, entry)
            if os.path.isfile(entry_path) and (entry.endswith('.yaml') or entry.endswith('.yml')) and not entry.startswith('.'):
                role_contracts.append(os.path.splitext(entry)[0])
    role_contracts.sort()

    # 4. Сканирование ADR (docs/adr)
    adr_dir = os.path.join(WORKSPACE_ROOT, "docs", "adr")
    adrs = []
    if os.path.exists(adr_dir):
        for entry in os.listdir(adr_dir):
            entry_path = os.path.join(adr_dir, entry)
            if os.path.isfile(entry_path) and entry.startswith('adr-') and entry.endswith('.md'):
                adrs.append(entry)
    adrs.sort()

    snapshot = {
        "skills_count": len(skills),
        "skills": skills,
        "workflows_count": len(workflows),
        "workflows": workflows,
        "role_contracts_count": len(role_contracts),
        "role_contracts": role_contracts,
        "adr_count": len(adrs),
        "adrs": adrs,
        "timestamp": datetime.now(timezone.utc).isoformat()
    }
    
    return snapshot

def write_reports(snapshot):
    reports_dir = os.path.join(WORKSPACE_ROOT, "docs", "reports")
    os.makedirs(reports_dir, exist_ok=True)

    # 1. Запись JSON снимка
    json_path = os.path.join(reports_dir, "repo_state_snapshot.json")
    with open(json_path, 'w', encoding='utf-8') as f:
        json.dump(snapshot, f, ensure_ascii=False, indent=2)
    print(f"✅ Успешно записан JSON снимок: {json_path}")

    # 2. Запись Markdown отчета
    md_path = os.path.join(reports_dir, "repo_state_snapshot.md")
    with open(md_path, 'w', encoding='utf-8') as f:
        f.write("# 📊 Снимок Состояния Репозитория (Repo Inventory Snapshot)\n\n")
        f.write(f"**Сгенерирован:** {snapshot['timestamp']} (UTC)\n\n")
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
            
    print(f"✅ Успешно записан Markdown отчет: {md_path}")

if __name__ == "__main__":
    snap = scan_repository()
    write_reports(snap)
