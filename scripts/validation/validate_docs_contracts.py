#!/usr/bin/env python3
"""
Antigravity Core — Docs-as-Code Master Validator
Основной валидатор контура управления документацией.
1. Запускает инвентаризацию repo_inventory.py
2. Автоматически обновляет счетчики (Skills, Workflows, Roles) в README.md (Строка 6)
3. Запускает валидатор ссылок find_broken_doc_links.py
4. Запускает валидатор имен ADR validate_adr_names.py
Возвращает exit 1 при любых нарушениях связности или формата.
"""
import os
import sys
import json
import re
import shutil
import subprocess

WORKSPACE_ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))

def run_helper_script(script_path):
    full_path = os.path.join(WORKSPACE_ROOT, script_path)
    if script_path == "scripts/audit/repo_inventory.py":
        uv = shutil.which("uv")
        if not uv:
            return False, "", "uv is required to run the inventory helper with its declared YAML dependency"
        result = subprocess.run(
            [uv, "run", "--project", "repos/packages/agent-os", "python", full_path],
            cwd=WORKSPACE_ROOT,
            capture_output=True,
            text=True,
        )
    else:
        result = subprocess.run([sys.executable, full_path], capture_output=True, text=True)
    return result.returncode == 0, result.stdout, result.stderr

def update_readme_stats(snapshot):
    readme_path = os.path.join(WORKSPACE_ROOT, "README.md")
    if not os.path.exists(readme_path):
        print("❌ Файл README.md не найден!")
        return False

    with open(readme_path, 'r', encoding='utf-8') as f:
        lines = f.readlines()

    updated = False
    # Ищем строку со статистикой. Обычно она содержит "Tiers: C1–C5"
    stats_pattern = re.compile(r'(Version:[\s\S]+│\s*Status:[\s\S]+│\s*Tiers:[\s\S]+│\s*Roles:)\s*(\d+)(\s*│\s*Workflows:)\s*(\d+)(\s*│\s*Skills:)\s*(\d+)')
    
    for idx, line in enumerate(lines):
        match = stats_pattern.search(line)
        if match:
            old_roles = int(match.group(2))
            old_workflows = int(match.group(4))
            old_skills = int(match.group(6))
            
            new_roles = snapshot["role_contracts_count"]
            new_workflows = snapshot["workflows_count"]
            new_skills = snapshot["skills_count"]

            if old_roles != new_roles or old_workflows != new_workflows or old_skills != new_skills:
                # Генерируем новую строку
                new_line = stats_pattern.sub(
                    rf"\1 {new_roles}\3 {new_workflows}\5 {new_skills}", line
                )
                lines[idx] = new_line
                updated = True
                print(f"🔄 README.md статистика обновлена: Roles: {old_roles}→{new_roles}, Workflows: {old_workflows}→{new_workflows}, Skills: {old_skills}→{new_skills}")
            break

    if updated:
        with open(readme_path, 'w', encoding='utf-8') as f:
            f.writelines(lines)
            
    return True

def main():
    print("🚦 Запуск Docs-as-Code Master Validator...")

    # Шаг 1. Запуск инвентаризации
    print("📦 Шаг 1: Запуск инвентаризации репозитория...")
    success, out, err = run_helper_script("scripts/audit/repo_inventory.py")
    if not success:
        print(f"❌ Ошибка инвентаризации:\n{err}")
        sys.exit(1)

    # Чтение снимка
    snapshot_path = os.path.join(WORKSPACE_ROOT, "docs", "reports", "repo_state_snapshot.json")
    with open(snapshot_path, 'r', encoding='utf-8') as f:
        snapshot = json.load(f)

    # Шаг 2. Авто-обновление README.md
    print("📝 Шаг 2: Проверка и обновление статистики в README.md...")
    update_readme_stats(snapshot)

    # Шаг 3. Запуск валидатора ADR имен
    print("📝 Шаг 3: Валидация именования ADR...")
    success_adr, out_adr, err_adr = run_helper_script("scripts/audit/validate_adr_names.py")
    if not success_adr:
        print(out_adr)
        print(f"❌ Валидация ADR имен зафейлилась:\n{err_adr}")
        sys.exit(1)
    else:
        print("✅ Именование ADR проверено.")

    # Шаг 4. Запуск валидатора битых ссылок
    print("🔗 Шаг 4: Поиск битых локальных ссылок в markdown документах...")
    success_links, out_links, err_links = run_helper_script("scripts/audit/find_broken_doc_links.py")
    if not success_links:
        print(out_links)
        print(f"❌ Обнаружены битые локальные ссылки в документах!\n{err_links}")
        sys.exit(1)
    else:
        print("✅ Проверка связности документов пройдена.")

    print("\n🎉 Docs-as-Code: Все гейты успешно пройдены! Документация в идеальном состоянии.")
    sys.exit(0)

if __name__ == "__main__":
    main()
