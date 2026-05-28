#!/usr/bin/env python3
"""
Antigravity Core — Release Readiness Validator
Оценивает общую готовность системы к релизу и выпускает итоговый вердикт:
- GREEN: Все тесты и проверки пройдены, дрейф отсутствует, ссылки целы.
- YELLOW: Обнаружены некритичные предупреждения.
- RED: Имеются критические блокирующие ошибки.
"""
import os
import sys
import subprocess

WORKSPACE_ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))

def run_validator(script_rel_path):
    full_path = os.path.join(WORKSPACE_ROOT, script_rel_path)
    result = subprocess.run([sys.executable, full_path], capture_output=True, text=True)
    return result.returncode == 0, result.stdout, result.stderr

def main():
    print("🚦 Оценка готовности системы к релизу...")
    
    gates = [
        {"name": "Реестр контрактов", "script": "scripts/validation/validate_contract_registry.py", "critical": True},
        {"name": "Матрица трассируемости", "script": "scripts/validation/validate_traceability_matrix.py", "critical": True},
        {"name": "Полнота Genesis v1", "script": "scripts/validation/validate_genesis_completeness.py", "critical": True},
        {"name": "Дрейф архитектуры", "script": "scripts/validation/validate_architecture_drift.py", "critical": True},
        {"name": "Docs-as-Code (Ссылки и ADR)", "script": "scripts/validation/validate_docs_contracts.py", "critical": True}
    ]
    
    red_flags = []
    yellow_flags = []
    
    for gate in gates:
        print(f"🔄 Проверка гейта: {gate['name']}...")
        success, out, err = run_validator(gate["script"])
        
        if success:
            print(f"✅ {gate['name']} — Пройден успешно.")
        else:
            status_msg = f"{gate['name']} зафейлился:\n{out}\n{err}"
            if gate["critical"]:
                print(f"❌ {gate['name']} — КРИТИЧЕСКИЙ СБОЙ!")
                red_flags.append(status_msg)
            else:
                print(f"⚠️ {gate['name']} — Предупреждение.")
                yellow_flags.append(status_msg)
                
    # Проверка устаревших файлов
    print("🔄 Поиск устаревших файлов (.DEPRECATED)...")
    dep_success, dep_out, dep_err = run_validator("scripts/audit/find_deprecated_refs.py")
    if not dep_success:
        print("⚠️ Обнаружены упоминания устаревших файлов.")
        yellow_flags.append(f"Устаревшие ссылки/файлы:\n{dep_out}")
    else:
        print("✅ Устаревшие файлы не обнаружены.")
        
    print("\n==========================================")
    print("📢 ИТОГОВЫЙ ВЕРДИКТ ГОТОВНОСТИ РЕЛИЗА:")
    
    if red_flags:
        print("🔴 СТАТУС: RED (К релизу НЕ готов)")
        print(f"Обнаружено критических блокирующих ошибок: {len(red_flags)}")
        for idx, flag in enumerate(red_flags, 1):
            print(f"\n[{idx}] {flag}")
        sys.exit(1)
        
    elif yellow_flags:
        print("🟡 СТАТУС: YELLOW (Готов с предупреждениями)")
        print(f"Количество предупреждений: {len(yellow_flags)}")
        for idx, flag in enumerate(yellow_flags, 1):
            print(f"\n[{idx}] {flag}")
        sys.exit(0)
        
    else:
        print("🟢 СТАТУС: GREEN (Абсолютно готов к продакшн-релизу!)")
        print("Все гейты качества успешно пройдены на 100%. Дрейф и ошибки отсутствуют.")
        sys.exit(0)

if __name__ == "__main__":
    main()
