#!/usr/bin/env python3
"""
Antigravity Core — Architecture Drift Validator
Проверяет синхронность runtime-first control-plane contract между
README.md, configs/agents/AGENTS.md и манифестом genesis/v1/00_MANIFEST.md.
"""
import os
import sys
import re

WORKSPACE_ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))

def main():
    print("🚦 Проверка дрейфа архитектуры...")
    
    readme_path = os.path.join(WORKSPACE_ROOT, "README.md")
    agents_path = os.path.join(WORKSPACE_ROOT, "configs/agents/AGENTS.md")
    manifest_path = os.path.join(WORKSPACE_ROOT, "genesis", "v1", "00_MANIFEST.md")
    
    if not os.path.exists(readme_path):
        print(f"❌ README.md не найден: {readme_path}")
        sys.exit(1)
        
    if not os.path.exists(agents_path):
        print(f"❌ AGENTS.md не найден: {agents_path}")
        sys.exit(1)
        
    if not os.path.exists(manifest_path):
        print(f"❌ Манифест не найден: {manifest_path}")
        sys.exit(1)
        
    # Чтение README.md
    with open(readme_path, "r", encoding="utf-8") as f:
        readme_content = f.read()
        
    # Чтение AGENTS.md
    with open(agents_path, "r", encoding="utf-8") as f:
        agents_content = f.read()
        
    # Чтение манифеста
    with open(manifest_path, "r", encoding="utf-8") as f:
        manifest_content = f.read()
        
    # 1. README должен ссылаться на канонические runtime-first команды и manifest
    required_readme_markers = [
        "make doctor",
        "make verify-core",
        "make verify-release",
        "configs/governance/repo_inventory_manifest.yaml",
        "reports/repo-inventory/latest.json",
    ]
    missing_markers = [marker for marker in required_readme_markers if marker not in readme_content]
    if missing_markers:
        print(f"❌ README.md не содержит канонические runtime-first маркеры: {', '.join(missing_markers)}")
        sys.exit(1)

    agents_version_match = re.search(r"Agent OS v(\d+\.\d+)", agents_content)
    if not agents_version_match:
        print("❌ Не удалось найти версию Agent OS в AGENTS.md!")
        sys.exit(1)
    agents_ver = agents_version_match.group(1)
    
    print(f"📋 Версия в AGENTS.md: {agents_ver}")
        
    # 2. Проверка статуса архитектуры
    agents_arch_match = re.search(r"Latest Arch Version:\*\*\s*`([^`]+)`", agents_content)
    if not agents_arch_match:
        # Пробуем более мягкий поиск, если разметка изменится
        agents_arch_match = re.search(r"Latest Arch Version.*`([^`]+)`", agents_content)
        
    if not agents_arch_match:
        print("❌ Не удалось найти Latest Arch Version в AGENTS.md!")
        sys.exit(1)
        
    agents_arch = agents_arch_match.group(1)
    print(f"📋 Активная архитектура в AGENTS.md: {agents_arch}")
    
    if agents_arch != "genesis/v1":
        print(f"❌ Ожидалась архитектура 'genesis/v1', получено '{agents_arch}'!")
        sys.exit(1)
        
    # 3. Проверка актуальности дат
    agents_date_match = re.search(r"Last Updated:\s*`([^`]+)`", agents_content)
    manifest_date_match = re.search(r"Date\*\*:\s*(\d{4}-\d{2}-\d{2})", manifest_content)
    
    if agents_date_match and manifest_date_match:
        agents_date = agents_date_match.group(1)
        manifest_date = manifest_date_match.group(1)
        print(f"📋 Дата обновления в AGENTS.md: {agents_date}")
        print(f"📋 Дата в манифесте: {manifest_date}")
        
        if agents_date != manifest_date:
            print(f"⚠️ Предупреждение: Даты в AGENTS.md ({agents_date}) и манифесте ({manifest_date}) не совпадают.")
            
    print("✅ Проверка дрейфа архитектуры успешно пройдена! Дрейф не обнаружен.")
    sys.exit(0)

if __name__ == "__main__":
    main()
