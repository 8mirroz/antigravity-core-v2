#!/usr/bin/env python3
"""
Antigravity Core — Master Control Plane Validator
Главная единая точка входа для проверки качества репозитория (Phases 0, 1, 2).
Запускает последовательно все проверки и завершается с кодом 0 только при 100% успехе.
"""
import os
import sys
import subprocess

WORKSPACE_ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))

def run_script(script_rel_path):
    full_path = os.path.join(WORKSPACE_ROOT, script_rel_path)
    print(f"\n🚀 Запуск: {script_rel_path}...")
    result = subprocess.run([sys.executable, full_path], capture_output=True, text=True)
    return result.returncode == 0, result.stdout, result.stderr

def main():
    print("==================================================")
    print("🚦 ANTIGRAVITY MASTER CONTROL PLANE VALIDATOR 🚦")
    print("==================================================")
    
    steps = [
        {"name": "Phase 0: Инвентаризация репозитория", "script": "scripts/audit/repo_inventory.py"},
        {"name": "Phase 0: Проверка именования ADR решений", "script": "scripts/audit/validate_adr_names.py"},
        {"name": "Phase 0: Поиск битых локальных ссылок", "script": "scripts/audit/find_broken_doc_links.py"},
        {"name": "Phase 0: Поиск устаревших файлов и путей", "script": "scripts/audit/find_deprecated_refs.py"},
        {"name": "Phase 0: Валидация интеграции ruflo", "script": "scripts/validation/validate_ruflo_integration.py"},
        {"name": "Phase 1: Валидация контрактов документации", "script": "scripts/validation/validate_docs_contracts.py"},
        {"name": "Phase 2: Валидация реестра контрактов", "script": "scripts/validation/validate_contract_registry.py"},
        {"name": "Phase 2: Валидация покрытия требований PRD", "script": "scripts/validation/validate_traceability_matrix.py"},
        {"name": "Phase 2: Валидация полноты контура Genesis", "script": "scripts/validation/validate_genesis_completeness.py"},
        {"name": "Phase 2: Валидация дрейфа архитектуры", "script": "scripts/validation/validate_architecture_drift.py"},
        {"name": "Phase 2: Валидация общей готовности к релизу", "script": "scripts/validation/validate_release_readiness.py"}
    ]
    
    failed_steps = []
    
    for idx, step in enumerate(steps, 1):
        print(f"\n[{idx}/{len(steps)}] {step['name']}")
        success, out, err = run_script(step["script"])
        
        # Выводим компактный результат
        if success:
            print(f"✅ {step['name']} — ПРОЙДЕН")
        else:
            print(f"❌ {step['name']} — ОШИБКА!")
            print(f"--- stdout ---\n{out}")
            if err.strip():
                print(f"--- stderr ---\n{err}")
            failed_steps.append(step["name"])
            
    print("\n==================================================")
    print("📊 ИТОГОВЫЙ ОТЧЕТ MASTER VALIDATOR:")
    
    if failed_steps:
        print("🔴 СТАТУС: FAIL (Обнаружены критические сбои!)")
        print(f"Всего зафейлено шагов: {len(failed_steps)}")
        for step_name in failed_steps:
            print(f"  - {step_name}")
        print("==================================================")
        sys.exit(1)
    else:
        print("🟢 СТАТУС: SUCCESS (Все гейты качества успешно пройдены!)")
        print("Репозиторий находится в идеальном, согласованном состоянии.")
        print("==================================================")
        sys.exit(0)

if __name__ == "__main__":
    main()
