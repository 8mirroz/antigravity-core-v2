#!/usr/bin/env python3
"""
beta_manager.py — управление изолированным sandbox-профилем zera-beta.

setup    — проверяет что zera-beta существует и готов к тестированию
promote  — копирует только config.yaml из zera-beta → zera (с backup)
rollback — сбрасывает zera-beta/config.yaml к дефолтному состоянию

Профиль zera-beta создаётся один раз вручную (уже создан).
setup НЕ клонирует zera — это было причиной таймаута (copytree сотен сессий).
"""
from __future__ import annotations

import logging
import os
import shutil
import sys
from datetime import datetime
from pathlib import Path

HERMES = Path.home() / ".hermes" / "profiles"
MAIN_DIR = HERMES / "zera"
BETA_DIR = HERMES / "zera-beta"
BACKUP_BASE = HERMES / "zera" / "backups"
LOG_FILE = MAIN_DIR / "logs" / "beta_manager.log"

LOG_FILE.parent.mkdir(parents=True, exist_ok=True)
logging.basicConfig(
    filename=str(LOG_FILE),
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(message)s",
)

# Только эти файлы переносятся при promote — не сессии, не память
PROMOTABLE_FILES = ["config.yaml"]


def setup_beta() -> int:
    """Проверяет что zera-beta готов к sandbox-тестированию."""
    if not BETA_DIR.exists():
        print(f"❌ zera-beta профиль не найден: {BETA_DIR}")
        print("   Создайте его: mkdir -p ~/.hermes/profiles/zera-beta")
        logging.error("zera-beta profile missing: %s", BETA_DIR)
        return 1

    config = BETA_DIR / "config.yaml"
    if not config.exists():
        print(f"❌ zera-beta/config.yaml не найден: {config}")
        logging.error("zera-beta config.yaml missing")
        return 1

    config_text = config.read_text()
    if "memory_enabled: false" not in config_text:
        print("❌ zera-beta config.yaml должен иметь memory_enabled: false")
        logging.error("zera-beta config.yaml missing memory_enabled: false")
        return 1

    print(f"✅ zera-beta готов к sandbox-тестированию: {BETA_DIR}")
    logging.info("zera-beta setup verified OK")
    return 0


def promote_beta() -> int:
    """Копирует promotable файлы из zera-beta → zera с backup."""
    if not BETA_DIR.exists():
        print("❌ zera-beta не найден — нечего промоутить")
        return 1

    BACKUP_BASE.mkdir(parents=True, exist_ok=True)
    ts = datetime.now().strftime("%Y%m%dT%H%M%SZ")
    backup_dir = BACKUP_BASE / f"pre_promote_{ts}"
    backup_dir.mkdir(parents=True, exist_ok=True)

    promoted: list[str] = []
    for fname in PROMOTABLE_FILES:
        beta_file = BETA_DIR / fname
        main_file = MAIN_DIR / fname
        if not beta_file.exists():
            continue
        # Backup current main file
        if main_file.exists():
            shutil.copy2(str(main_file), str(backup_dir / fname))
        # Copy beta → main
        shutil.copy2(str(beta_file), str(main_file))
        # Fix profile_name if needed
        if fname == "config.yaml":
            text = main_file.read_text()
            text = text.replace("profile_name: zera-beta", "profile_name: zera")
            main_file.write_text(text)
        promoted.append(fname)

    if promoted:
        print(f"✅ Promoted: {', '.join(promoted)} | backup: {backup_dir}")
        logging.info("Promoted %s from zera-beta → zera. Backup: %s", promoted, backup_dir)
    else:
        print("ℹ️  Нет файлов для promote")
    return 0


def rollback_beta() -> int:
    """Сбрасывает zera-beta/config.yaml к дефолтному состоянию."""
    config = BETA_DIR / "config.yaml"
    if not config.exists():
        print("ℹ️  zera-beta/config.yaml не существует — rollback не нужен")
        return 0

    # Восстанавливаем из последнего backup если есть
    backups = sorted(BACKUP_BASE.glob("pre_promote_*")) if BACKUP_BASE.exists() else []
    if backups:
        last_backup = backups[-1] / "config.yaml"
        if last_backup.exists():
            shutil.copy2(str(last_backup), str(config))
            print(f"✅ Rollback: zera-beta/config.yaml восстановлен из {last_backup}")
            logging.info("Rollback: restored zera-beta config from %s", last_backup)
            return 0

    print("ℹ️  Нет backup для rollback — zera-beta остаётся как есть")
    logging.info("Rollback: no backup found, zera-beta unchanged")
    return 0


if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Использование: python beta_manager.py [setup|promote|rollback]")
        sys.exit(1)

    cmd = sys.argv[1]
    if cmd == "setup":
        sys.exit(setup_beta())
    elif cmd == "promote":
        sys.exit(promote_beta())
    elif cmd == "rollback":
        sys.exit(rollback_beta())
    else:
        print(f"Неизвестная команда: {cmd}")
        sys.exit(1)
