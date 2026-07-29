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
from pathlib import Path

WORKSPACE_ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))

def run_command(command, cwd=WORKSPACE_ROOT):
    result = subprocess.run(command, cwd=cwd, capture_output=True, text=True)
    return result.returncode == 0, result.stdout, result.stderr

def run_validator(script_rel_path):
    full_path = os.path.join(WORKSPACE_ROOT, script_rel_path)
    agent_os_dir = os.path.join(WORKSPACE_ROOT, "repos", "packages", "agent-os")
    return run_command(["uv", "run", "--project", agent_os_dir, "python", full_path], cwd=WORKSPACE_ROOT)


def validate_release_doc_contract():
    release_doc = os.path.join(WORKSPACE_ROOT, "genesis", "v1", "13_RELEASE_PROTOCOL.md")
    required_commands = ["make doctor", "make verify-core", "make verify-release"]
    with open(release_doc, "r", encoding="utf-8") as f:
        content = f.read()
    return [command for command in required_commands if command not in content]


def resolve_verdict_output_dir(workspace_root: str) -> tuple[str, str | None]:
    """Return a writable verdict directory without following a broken output link."""
    preferred = Path(workspace_root) / "outputs"
    if preferred.is_dir():
        return str(preferred), None
    if os.path.lexists(preferred):
        fallback = Path(workspace_root) / "reports" / "release-readiness"
        return str(fallback), f"outputs is not a usable directory; using {fallback}"
    return str(preferred), None

def main():
    print("🚦 Оценка готовности системы к релизу...")
    
    gates = [
        {"name": "Canonical core verification", "command": ["make", "verify-core"], "critical": True},
        {"name": "Core inventory artifact", "command": ["make", "inventory"], "critical": True},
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
        if "command" in gate:
            success, out, err = run_command(gate["command"])
        else:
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

    missing_commands = validate_release_doc_contract()
    if missing_commands:
        print("❌ Release protocol doc contract violated.")
        red_flags.append("Release protocol is missing canonical commands: " + ", ".join(missing_commands))
    else:
        print("✅ Release protocol references canonical root commands.")
        
    print("\n==========================================")
    print("📢 ИТОГОВЫЙ ВЕРДИКТ ГОТОВНОСТИ РЕЛИЗА:")
    
    verdict_status = "GREEN"
    exit_code = 0
    if red_flags:
        verdict_status = "RED"
        exit_code = 1
    elif yellow_flags:
        verdict_status = "YELLOW"
        exit_code = 0

    verdict_payload = {
        "status": verdict_status,
        "exit_code": exit_code,
        "critical_errors": len(red_flags),
        "warnings": len(yellow_flags),
        "red_flags": red_flags,
        "yellow_flags": yellow_flags,
    }

    out_dir, output_warning = resolve_verdict_output_dir(WORKSPACE_ROOT)
    if output_warning:
        print(f"ℹ️ {output_warning}")
    os.makedirs(out_dir, exist_ok=True)
    verdict_path = os.path.join(out_dir, "release_verdict.json")
    try:
        import json
        with open(verdict_path, "w", encoding="utf-8") as f:
            json.dump(verdict_payload, f, ensure_ascii=False, indent=2)
        print(f"📄 Машинно-читаемый вердикт сохранен в: {verdict_path}")
    except Exception as e:
        print(f"⚠️ Не удалось сохранить verdict json: {e}")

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
