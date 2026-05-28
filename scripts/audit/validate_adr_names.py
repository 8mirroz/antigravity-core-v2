#!/usr/bin/env python3
"""
Antigravity Core — ADR Naming Validator
Скрипт проверяет имена файлов в директории docs/adr/:
- Должны быть в нижнем регистре (lowercase)
- Слова разделены дефисами (-)
- Формат: adr-{три цифры}-{название}.md (или adr-template.md)
"""
import os
import re

WORKSPACE_ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
ADR_DIR = os.path.join(WORKSPACE_ROOT, "docs", "adr")

# Регулярные выражения для валидных имен
ADR_PATTERN = re.compile(r'^adr-\d{3}-[a-z0-9-]+\.md$')
TEMPLATE_PATTERN = re.compile(r'^adr-template\.md$')
SPECIAL_EXCEPTIONS = {
    "adr-index.md",
    "adr-agent-os-v2-2026-02-16.md",
    "baseline-2026-03-11.md",
    "baseline-metrics.json",
    "memory-architecture-fix-spec.md",
    "self-learning-enforcement-spec.md",
    "transformation-metrics.md",
    "workflow-logic-rewrites-2026-03-11.md"
}

def validate_adr_filenames():
    if not os.path.exists(ADR_DIR):
        print(f"⚠️ Директория ADR не найдена: {ADR_DIR}")
        return [], 0

    invalid_files = []
    total_adr_files = 0

    for file in os.listdir(ADR_DIR):
        file_path = os.path.join(ADR_DIR, file)
        
        # Проверяем только файлы
        if os.path.isfile(file_path):
            total_adr_files += 1
            
            # Пропускаем исключения (служебные спецификации и метрики)
            if file in SPECIAL_EXCEPTIONS:
                continue

            # Валидируем по паттернам
            if not ADR_PATTERN.match(file) and not TEMPLATE_PATTERN.match(file):
                invalid_files.append(file)

    return invalid_files, total_adr_files

if __name__ == "__main__":
    print("🔍 Валидация именования файлов в docs/adr/...")
    invalid, checked = validate_adr_filenames()
    print(f"📊 Всего файлов проверено: {checked}")

    if not invalid:
        print("✅ Все файлы ADR имеют корректный формат наименования.")
        exit(0)
    else:
        print(f"❌ Найдено некорректно именованных файлов ADR: {len(invalid)}")
        for file in invalid:
            print(f"  - Неверное имя: \033[91m{file}\033[0m (Ожидается: `adr-xxx-name.md` в нижнем регистре с дефисами)")
        exit(1)
