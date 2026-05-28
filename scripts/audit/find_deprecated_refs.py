#!/usr/bin/env python3
"""
Antigravity Core — Deprecated References Finder
Скрипт сканирует файлы в репозитории на предмет наличия упоминаний
устаревших конфигураций или файлов с суффиксом .DEPRECATED.
Помогает поддерживать чистоту кодовой базы при рефакторинге.
"""
import os

WORKSPACE_ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))

EXCLUDE_DIRS = {
    ".git", ".pytest_cache", ".ruff_cache", "venv", ".venv", "node_modules",
    "repos/packages/memfree", "repos/packages/gsap-public", "migration", "sandbox", "templates"
}

DEPRECATED_MARKERS = [
    ".DEPRECATED",
    "model_router.yaml", # Устаревший роутер
    "model_routing.json"  # Устаревший JSON-роутинг
]

def should_skip_dir(dir_path):
    rel_path = os.path.relpath(dir_path, WORKSPACE_ROOT)
    for exclude in EXCLUDE_DIRS:
        if rel_path == exclude or rel_path.startswith(exclude + os.sep):
            return True
    return False

def scan_file_for_deprecated(file_path):
    findings = []
    
    # Пропускаем сам скрипт
    if file_path == os.path.abspath(__file__):
        return findings

    try:
        with open(file_path, 'r', encoding='utf-8', errors='ignore') as f:
            for line_idx, line in enumerate(f, 1):
                # Игнорируем строки комментариев, которые описывают удаление deprecated
                if "DEPRECATED" in line and "#" in line and "удалить" in line.lower():
                    continue
                
                for marker in DEPRECATED_MARKERS:
                    if marker in line:
                        # Фиксируем нахождение
                        findings.append({
                            "line": line_idx,
                            "marker": marker,
                            "content": line.strip()
                        })
    except Exception:
        pass

    return findings

def scan_all_files():
    all_findings = {}
    total_checked = 0
    total_findings_count = 0

    for root, dirs, files in os.walk(WORKSPACE_ROOT):
        dirs[:] = [d for d in dirs if not should_skip_dir(os.path.join(root, d))]

        for file in files:
            file_path = os.path.join(root, file)
            # Сканируем только текстовые/кодовые файлы
            if file.endswith(('.md', '.py', '.yaml', '.yml', '.json', '.sh', '.jsonl')):
                total_checked += 1
                findings = scan_file_for_deprecated(file_path)
                if findings:
                    rel_file = os.path.relpath(file_path, WORKSPACE_ROOT)
                    all_findings[rel_file] = findings
                    total_findings_count += len(findings)

    return all_findings, total_checked, total_findings_count

if __name__ == "__main__":
    print("🔍 Поиск упоминаний deprecated-файлов в кодовой базе...")
    findings, checked, count = scan_all_files()
    print(f"📊 Проверено текстовых файлов: {checked}")
    
    if count == 0:
        print("✅ Ни одного упоминания устаревших (.DEPRECATED) файлов не найдено.")
        exit(0)
    else:
        print(f"⚠️ Найдено упоминаний устаревших элементов: {count}\n")
        for file, matches in findings.items():
            print(f"Файл: \033[94m{file}\033[0m")
            for match in matches:
                print(f"  - Строка {match['line']}: Найдено \"{match['marker']}\" -> `{match['content']}`")
            print()
        # Возвращаем 0, так как это предупреждение, а не жесткая блокировка, 
        # чтобы дать разработчику возможность почистить ссылки без срыва сборки.
        exit(0)
