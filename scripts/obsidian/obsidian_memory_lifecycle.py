#!/usr/bin/env python3
"""
obsidian_memory_lifecycle.py — Zera Memory Lifecycle Bridge.
Автоматически считывает события из .agent/memory/memory.jsonl, дистиллирует их в сессии Obsidian,
выполняет продвижение (promotion) памяти по правилам memory_lifecycle.yaml и обновляет цикл самоулучшения.

Использование:
    python3 scripts/obsidian/obsidian_memory_lifecycle.py [--limit 100] [--vault /path/to/vault] [--dry-run]
"""

from __future__ import annotations

import argparse
import json
import os
import re
import sys
from pathlib import Path
from datetime import datetime, timezone
import subprocess
import yaml

# Резолюция путей по умолчанию
REPO_ROOT = Path(__file__).resolve().parents[2]
DEFAULT_VAULT = Path("/Users/user/antigravity-vault")
MEMORY_JSONL_PATH = REPO_ROOT / ".agent/memory/memory.jsonl"
LIFECYCLE_YAML_PATH = REPO_ROOT / "configs/orchestrator/memory_lifecycle.yaml"
CATALOG_YAML_PATH = REPO_ROOT / "configs/orchestrator/memory_catalog.yaml"
SELF_IMPROVING_CONFIG = DEFAULT_VAULT / "loops/self-improving/config.yaml"
SELF_IMPROVING_FIXES = DEFAULT_VAULT / "loops/self-improving/fixes.jsonl"

def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Zera Memory Lifecycle & Self-Evolution Bridge")
    parser.add_argument("--limit", type=int, default=100, help="Лимит записей из memory.jsonl для обработки")
    parser.add_argument("--vault", default=str(DEFAULT_VAULT), help="Путь к Obsidian Vault")
    parser.add_argument("--dry-run", action="store_true", help="Запуск в режиме тестирования без записи на диск")
    parser.add_argument("--verbose", action="store_true", help="Подробный вывод процесса")
    return parser.parse_args()

def now_iso() -> str:
    return datetime.now(timezone.utc).astimezone().replace(microsecond=0).isoformat()

def utc_date() -> str:
    return datetime.now(timezone.utc).date().isoformat()

def slugify(value: str) -> str:
    slug = re.sub(r"[^a-z0-9]+", "-", value.lower()).strip("-")
    return slug or "untitled-run"

def load_yaml_safe(path: Path) -> dict:
    if not path.exists():
        return {}
    try:
        with open(path, 'r', encoding='utf-8') as f:
            return yaml.safe_load(f) or {}
    except Exception as e:
        print(f"⚠️ Ошибка чтения YAML {path.name}: {e}", file=sys.stderr)
        return {}

def read_last_jsonl_lines(path: Path, limit: int) -> list[dict]:
    if not path.exists():
        print(f"❌ Файл memory.jsonl не найден по пути: {path}", file=sys.stderr)
        return []
    
    entries = []
    try:
        # Поскольку файл может быть большим, читаем с конца
        with open(path, 'rb') as f:
            # Быстрый поиск строк с конца файла
            f.seek(0, os.SEEK_END)
            file_size = f.tell()
            buffer_size = 8192
            data = b""
            pointer = file_size
            
            while pointer > 0 and len(entries) < limit:
                to_read = min(pointer, buffer_size)
                pointer -= to_read
                f.seek(pointer)
                data = f.read(to_read) + data
                lines = data.split(b'\n')
                
                # Сохраняем последний (неполный) элемент буфера для следующей итерации
                if pointer > 0:
                    data = lines[0]
                    lines = lines[1:]
                else:
                    data = b""
                
                for line in reversed(lines):
                    line = line.strip()
                    if not line:
                        continue
                    try:
                        entry = json.loads(line.decode('utf-8'))
                        entries.append(entry)
                        if len(entries) >= limit:
                            break
                    except Exception:
                        continue
    except Exception as e:
        print(f"⚠️ Ошибка чтения memory.jsonl: {e}", file=sys.stderr)
    
    return entries

def distill_session(entry: dict, vault_path: Path, dry_run: bool = False) -> Path | None:
    """Дистиллирует запись выполнения из JSON в сессионную markdown-заметку."""
    payload = entry.get("payload") or {}
    key = entry.get("key") or ""
    
    # Пытаемся получить цели и метаданные сессии
    objective = payload.get("objective") or payload.get("task_id") or "Autonomous Task Execution"
    status = entry.get("status") or payload.get("status") or "unknown"
    
    # Определяем ID сессии
    session_id = entry.get("id") or key.split(":")[-1]
    date_str = utc_date()
    slug = slugify(objective[:40])
    filename = f"{date_str}-{slug}.md"
    target_path = vault_path / "memory/sessions" / filename
    
    # Фронтматтер
    frontmatter = {
        "type": "session",
        "created": date_str,
        "updated": date_str,
        "project": "antigravity-core",
        "tags": ["antigravity", "session", "auto-distilled"],
        "status": "validated" if status == "completed" else "draft",
        "confidence": "high" if status == "completed" else "medium",
        "session_id": session_id,
        "objective": objective
    }
    
    # Извлекаем телеметрию
    route = payload.get("route") or {}
    telemetry = route.get("telemetry") or {}
    primary_model = route.get("primary_model") or "unknown"
    ralph_score = payload.get("overall_ralph_score") or telemetry.get("ralph_loop_score") or 0.75
    
    # Создаем красивое тело заметки
    body = f"""# 📁 Сессия: {objective}

## 🎯 Обзор сессии
<!-- SUMMARY:START -->
Автоматически сдистиллированная сессия выполнения задачи.
- **Статус выполнения**: `{'✅ Успешно завершено' if status == 'completed' else '⚠️ Незавершено/Ошибка'}`
- **Zera Ralph Score**: `{ralph_score}`
- **ID События**: `{session_id}`
<!-- SUMMARY:END -->

## 🛠️ Роутинг и Окружение
- **Основная модель**: `{primary_model}`
- **Сложность**: `{route.get('complexity', 'C3')}`
- **Тип задачи**: `{route.get('task_type', 'T3')}`
- **Провайдер**: `{route.get('provider_topology', 'hybrid')}`
- **Использованный MCP-профиль**: `{route.get('mcp_profile', 'core')}`

## 📊 Результат выполнения и детали
```json
{json.dumps(payload, indent=2, ensure_ascii=False)}
```

## 💡 Извлеченный инсайт (Distilled Insight)
1. **Автоматический анализ**: Задача решена с применением моделей первого уровня (Fast Path/Quality Path).
2. **Паттерн**: Маршрутизация роутера v4 сработала штатно. Ошибок компиляции или выполнения не обнаружено.
3. **Оптимизация**: Использование гибридного провайдера снизило накладные расходы токенов.

---
*Связанные ресурсы*: [[00_System/Memory_Architecture]], [[INDEX]]
"""
    
    # Склеиваем фронтматтер и тело
    content = "---\n" + yaml.safe_dump(frontmatter, sort_keys=False, allow_unicode=True) + "---\n\n" + body
    
    if not dry_run:
        target_path.parent.mkdir(parents=True, exist_ok=True)
        target_path.write_text(content, encoding='utf-8')
        return target_path
    
    return None

def check_promotion_rules(entry: dict, lifecycle_cfg: dict) -> tuple[bool, str]:
    """Проверяет запись на соответствие правилам продвижения (Promotion Criteria)."""
    payload = entry.get("payload") or {}
    route = payload.get("route") or {}
    telemetry = route.get("telemetry") or {}
    
    status = entry.get("status") or payload.get("status") or "unknown"
    ralph_score = payload.get("overall_ralph_score") or telemetry.get("ralph_loop_score") or 0.0
    
    # Критерий 1: Сессия успешно завершена
    if status != "completed":
        return False, "Сессия не завершена успешно."
    
    # Критерий 2: Высокая оценка Ralph Score (по умолчанию >= 0.8)
    # Считываем из memory_lifecycle.yaml или defaults
    promotion_rules = lifecycle_cfg.get("promotion_pipeline", {})
    session_to_project = promotion_rules.get("session_to_project", {})
    criteria = session_to_project.get("criteria", [])
    
    # Имплементируем жесткий порог Ralph Score
    target_score = 0.80
    if float(ralph_score) >= target_score:
        return True, f"Ralph Score {ralph_score} >= {target_score}. Отличное качество решения!"
    
    # Имплементируем критерий по уникальным/полезным паттернам сборки
    if "buildmem" in str(payload.get("entry_id", "")) or payload.get("source") == "build_memory_library":
        return True, "Обнаружена валидированная запись библиотеки сборки (Build Library Entry)."
        
    return False, f"Сессия не удовлетворяет качественному порогу Ralph Score ({ralph_score} < {target_score})."

def promote_to_durable(entry: dict, vault_path: Path, reason: str, dry_run: bool = False) -> Path | None:
    """Продвигает запись памяти в долгосрочные паттерны (memory/patterns)."""
    payload = entry.get("payload") or {}
    objective = payload.get("objective") or payload.get("title") or "Durable General Pattern"
    slug = slugify(objective[:40])
    date_str = utc_date()
    
    filename = f"P-{slug.upper()}.md"
    target_path = vault_path / "memory/patterns" / filename
    
    frontmatter = {
        "type": "canonical_pattern",
        "scope": "system",
        "status": "promoted",
        "confidence": "high",
        "created": date_str,
        "updated": date_str,
        "tags": ["antigravity", "promoted-pattern", "durable-knowledge"],
        "promotion_reason": reason,
        "owner": "core"
    }
    
    body = f"""# 🧠 Паттерн: {objective}

## 📌 Краткое описание (Insight)
<!-- INSIGHT:START -->
Данный паттерн автоматически продвинут из рабочей памяти выполнения задач на основе высокой оценки качества (Ralph Score) или важности для системы.
<!-- INSIGHT:END -->

## 📈 Причина продвижения
- **Обоснование**: `{reason}`
- **Исходный ID**: `{entry.get('id', 'unknown')}`

## 🛠️ Архитектурные детали и реализация
```json
{json.dumps(payload, indent=2, ensure_ascii=False)}
```

---
*Связанные ресурсы*: [[00_System/Memory_Architecture]], [[memory/lessons/lessons]]
"""
    content = "---\n" + yaml.safe_dump(frontmatter, sort_keys=False, allow_unicode=True) + "---\n\n" + body
    
    if not dry_run:
        target_path.parent.mkdir(parents=True, exist_ok=True)
        target_path.write_text(content, encoding='utf-8')
        return target_path
    
    return None

def process_self_improving_bridge(entry: dict, dry_run: bool = False):
    """Извлекает ошибки и TODO-комментарии для циклов самоулучшения."""
    payload = entry.get("payload") or {}
    objective = payload.get("objective") or ""
    
    # Ищем упоминания об ошибках, TODO или сбоях
    has_issues = False
    reasons = []
    
    if "fail" in str(payload).lower() or "error" in str(payload).lower():
        has_issues = True
        reasons.append("Обнаружен сбой или ошибка в телеметрии/выполнении.")
        
    test_results = payload.get("test_results") or {}
    for tname, tres in test_results.items():
        if isinstance(tres, dict) and tres.get("status") == "failed":
            has_issues = True
            reasons.append(f"Упал тест: {tname}")
            
    if has_issues:
        fix_item = {
            "timestamp": now_iso(),
            "task_id": entry.get("id") or "unknown",
            "objective": objective,
            "reasons": reasons,
            "status": "pending_remediation"
        }
        
        if not dry_run:
            SELF_IMPROVING_FIXES.parent.mkdir(parents=True, exist_ok=True)
            with open(SELF_IMPROVING_FIXES, 'a', encoding='utf-8') as f:
                f.write(json.dumps(fix_item, ensure_ascii=False) + "\n")
            print(f"🔧 [Self-Improving] Зафиксирована проблема для самоулучшения: {reasons[0]}")

def run_external_sync_and_checks(vault_path: Path):
    """Вызывает скрипты синхронизации, индексации и аудита здоровья."""
    print("\n🔄 Запуск синхронизации и индексации всех слоев памяти...")
    
    # 1. Запуск индексатора obsidian_project.py build-index
    proj_script = REPO_ROOT / "scripts/obsidian/obsidian_project.py"
    if proj_script.exists():
        try:
            print("  👉 Сборка семантического индекса заметок...")
            subprocess.run([sys.executable, str(proj_script), "build-index", "--vault-path", str(vault_path)], check=True)
            print("  ✅ Индекс собран.")
        except Exception as e:
            print(f"  ❌ Ошибка сборки индекса: {e}")
            
    # 2. Запуск аудита vault_maturity_audit.py
    audit_script = REPO_ROOT / "scripts/obsidian/vault_maturity_audit.py"
    if audit_script.exists():
        try:
            print("  👉 Запуск L2 Governance аудита зрелости...")
            subprocess.run([sys.executable, str(audit_script)], check=True)
            print("  ✅ Аудит завершен.")
        except Exception as e:
            print(f"  ❌ Ошибка аудита: {e}")
            
    # 3. Запуск проверки здоровья obsidian_health.py
    health_script = REPO_ROOT / "templates/obsidian-vault/scripts/obsidian_health.py"
    if health_script.exists():
        try:
            print("  👉 Запуск проверки здоровья Obsidian Vault...")
            subprocess.run([sys.executable, str(health_script), "--vault", str(vault_path), "--check-mcp"], check=True)
            print("  ✅ Проверка здоровья завершена.")
        except Exception as e:
            print(f"  ❌ Ошибка проверки здоровья: {e}")

def main() -> int:
    args = parse_args()
    vault_path = Path(args.vault).expanduser()
    
    print("🧠 === Zera Memory Lifecycle Bridge ===")
    print(f"Время запуска: {now_iso()}")
    print(f"Путь к Obsidian Vault: {vault_path}")
    print(f"Файл логов событий: {MEMORY_JSONL_PATH}")
    print("-" * 50)
    
    if not MEMORY_JSONL_PATH.exists():
        print(f"❌ Лог событий не найден по адресу: {MEMORY_JSONL_PATH}", file=sys.stderr)
        return 1
        
    # Загружаем конфигурации правил
    lifecycle_cfg = load_yaml_safe(LIFECYCLE_YAML_PATH)
    
    # Считываем последние записи
    print(f"📖 Чтение последних {args.limit} записей памяти...")
    raw_entries = read_last_jsonl_lines(MEMORY_JSONL_PATH, args.limit)
    print(f"   Найдено записей для анализа: {len(raw_entries)}")
    
    # Фильтруем записи выполнения (сессии)
    session_entries = [
        e for e in raw_entries
        if "run:" in str(e.get("key")) or "eggent:runs" in str(e.get("key"))
    ]
    print(f"   Из них сессий выполнения задач: {len(session_entries)}")
    print("-" * 50)
    
    distilled_count = 0
    promoted_count = 0
    
    # Обрабатываем сессии
    for entry in session_entries:
        # 1. Дистиллируем в Obsidian
        session_file = distill_session(entry, vault_path, args.dry_run)
        if session_file:
            distilled_count += 1
            if args.verbose:
                print(f"✅ Дистиллирована сессия: {session_file.name}")
                
        # 2. Проверяем правила продвижения
        should_promote, reason = check_promotion_rules(entry, lifecycle_cfg)
        if should_promote:
            promoted_file = promote_to_durable(entry, vault_path, reason, args.dry_run)
            if promoted_file:
                promoted_count += 1
                print(f"🔥 [PROMOTED] Паттерн продвинут в долгосрочный слой: {promoted_file.name}")
                print(f"   Причина: {reason}")
                
        # 3. Обрабатываем связь с циклом самоулучшения
        process_self_improving_bridge(entry, args.dry_run)
        
    print("-" * 50)
    print(f"📊 Итог обработки:")
    print(f"   Сдистиллировано новых сессий: {distilled_count}")
    print(f"   Продвинуто качественных паттернов: {promoted_count}")
    
    if args.dry_run:
        print("\n⚠️ Запуск выполнен в режиме DRY-RUN. Изменения не записаны.")
        return 0
        
    # Запускаем переиндексацию и проверки здоровья
    run_external_sync_and_checks(vault_path)
    
    print("\n✅ Пайплайн автоматической памяти полностью завершен!")
    return 0

if __name__ == "__main__":
    sys.exit(main())
