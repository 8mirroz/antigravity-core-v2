#!/usr/bin/env python3
"""
Antigravity Core — Broken Document Links Finder
Скрипт рекурсивно ищет файлы .md в проекте, извлекает локальные ссылки
и проверяет их физическое существование на диске.
Игнорирует внешние URL (http/https), локальные якори (#) и папки внешних зависимостей.
"""
import os
import re

WORKSPACE_ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))

# Папки для исключения при поиске .md файлов
EXCLUDE_DIRS = {
    ".git", ".pytest_cache", ".ruff_cache", "venv", ".venv", "node_modules",
    "repos/packages/memfree", "repos/packages/gsap-public", "migration", "sandbox", "templates"
}

# Регулярное выражение для поиска стандартных markdown ссылок: [текст](ссылка)
LINK_REGEX = re.compile(r'\[([^\]]+)\]\(([^)]+)\)')

def should_skip_dir(dir_path):
    rel_path = os.path.relpath(dir_path, WORKSPACE_ROOT)
    for exclude in EXCLUDE_DIRS:
        if rel_path == exclude or rel_path.startswith(exclude + os.sep):
            return True
    return False

def check_file_links(file_path):
    broken_links = []
    
    with open(file_path, 'r', encoding='utf-8', errors='ignore') as f:
        content = f.read()

    # 1. Исключаем блоки многострочного кода ``` ... ```
    content_clean = re.sub(r'```[\s\S]*?```', '', content)
    # 2. Исключаем инлайн-код `...`
    content_clean = re.sub(r'`[^`\n]+`', '', content_clean)

    matches = LINK_REGEX.findall(content_clean)
    for text, url in matches:
        # Очищаем URL от возможных параметров/якорей
        url_clean = url.split('#')[0].strip()
        
        # Пропускаем внешние ссылки, почту, переменные окружения и чистые якори
        if not url_clean or url_clean.startswith(('http://', 'https://', 'mailto:', '$', '#')):
            continue

        # Пропускаем абсолютные локальные ссылки Obsidian Vault, которые могут не существовать вне рабочего окружения
        if url_clean.startswith('file:///Users/user/Documents/'):
            continue

        # Проверяем file:/// ссылки
        if url_clean.startswith('file:///'):
            target_path = url_clean.replace('file://', '')
        else:
            # Считаем относительный путь от текущего файла
            target_path = os.path.abspath(os.path.join(os.path.dirname(file_path), url_clean))

        # Проверяем, существует ли целевой файл/директория
        if not os.path.exists(target_path):
            broken_links.append({
                "text": text,
                "url": url,
                "resolved_path": target_path
            })

def is_active_doc(file_path):
    rel_path = os.path.relpath(file_path, WORKSPACE_ROOT)
    
    # 1. Разрешаем корневые файлы
    if rel_path in ["README.md", "RULES.md"]:
        return True
        
    # 2. Разрешаем configs/agents
    if rel_path in [os.path.join("configs", "agents", "AGENTS.md"), os.path.join("configs", "agents", "RULES.md")]:
        return True
        
    # 3. Разрешаем docs/AGENT_ONBOARDING.md
    if rel_path == os.path.join("docs", "AGENT_ONBOARDING.md"):
        return True

    # 4. Разрешаем только активные директории документации
    allowed_dirs = [
        os.path.join("docs", "ki"),
        os.path.join("docs", "adr"),
        os.path.join("docs", "architecture"),
        os.path.join("docs", "checklists")
    ]
    
    for allowed in allowed_dirs:
        if rel_path == allowed or rel_path.startswith(allowed + os.sep):
            return True
            
    return False

def scan_all_docs():
    all_broken = {}
    total_checked_files = 0
    total_broken_count = 0

    for root, dirs, files in os.walk(WORKSPACE_ROOT):
        # Исключаем ненужные директории in-place
        dirs[:] = [d for d in dirs if not should_skip_dir(os.path.join(root, d))]

        for file in files:
            if file.endswith('.md'):
                file_path = os.path.join(root, file)
                if is_active_doc(file_path):
                    total_checked_files += 1
                    
                    broken = check_file_links(file_path)
                    if broken:
                        rel_file = os.path.relpath(file_path, WORKSPACE_ROOT)
                        all_broken[rel_file] = broken
                        total_broken_count += len(broken)

    return all_broken, total_checked_files, total_broken_count

if __name__ == "__main__":
    print("🔍 Сканирование репозитория на битые ссылки...")
    broken, checked, count = scan_all_docs()
    print(f"📊 Проверено файлов .md: {checked}")
    
    if count == 0:
        print("✅ Поздравляем! Битых локальных ссылок не обнаружено.")
        exit(0)
    else:
        print(f"❌ Найдено битых локальных ссылок: {count}\n")
        for file, links in broken.items():
            print(f"Файл: \033[94m{file}\033[0m")
            for link in links:
                print(f"  - Ссылка: \"{link['text']}\" -> `{link['url']}`")
                print(f"    Физический путь не найден: \033[91m{link['resolved_path']}\033[0m")
            print()
        exit(1)
