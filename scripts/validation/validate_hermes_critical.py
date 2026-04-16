#!/usr/bin/env python3
"""
validate_hermes_critical.py — проверяет и автоматически исправляет критические ремонты.

CR-1: Нет inline secrets в profiles/zera/config.yaml (self-healing: патчит файл)
CR-2: Workspace root консистентен во всех трёх слоях конфига
CR-3: Evolution loop разблокирован
       - zera-beta profile существует с memory_enabled: false
       - scout_daemon.py symlink → scripts/internal/scout_daemon.py
       - beta_manager.py symlink → scripts/internal/beta_manager.py
       - task_outcomes.jsonl существует

Запуск: python3 scripts/validation/validate_hermes_critical.py
Exit 0 = OK, Exit 1 = есть неисправимые проблемы.
"""
from __future__ import annotations

import json
import re
import sys
from pathlib import Path

HERMES = Path.home() / ".hermes"
ZERA_CONFIG = HERMES / "profiles" / "zera" / "config.yaml"
ZERA_CONFIG_BAK = HERMES / "profiles" / "zera" / "config.yaml.bak"
ZERA_SOUL = HERMES / "profiles" / "zera" / "SOUL.md"
ROOT_CONFIG = HERMES / "config.yaml"
BETA_CONFIG = HERMES / "profiles" / "zera-beta" / "config.yaml"

SCRIPTS = Path("/Users/user/antigravity-core/scripts")
SCOUT_SYMLINK = SCRIPTS / "scout_daemon.py"
SCOUT_TARGET = SCRIPTS / "internal" / "scout_daemon.py"
BETA_MGR_SYMLINK = SCRIPTS / "beta_manager.py"
BETA_MGR_TARGET = SCRIPTS / "internal" / "beta_manager.py"
TASK_OUTCOMES = Path("/Users/user/antigravity-core/.agent/metrics/task_outcomes.jsonl")

CANONICAL_WORKSPACE = "/Users/user/antigravity-core"

# Token pattern — matches Telegram bot tokens
_TELEGRAM_TOKEN_RE = re.compile(r"\d{9,10}:AA[A-Za-z0-9_-]{33}")

INLINE_SECRET_PATTERNS = [
    (_TELEGRAM_TOKEN_RE, "Telegram bot token"),
    (re.compile(r"sk-[A-Za-z0-9]{20,}"), "OpenAI key"),
    (re.compile(r"sbp_[0-9a-f]{20,}"), "Supabase key"),
    (re.compile(r"AIza[0-9A-Za-z_-]{20,}"), "Google key"),
]

errors: list[str] = []
warnings: list[str] = []
healed: list[str] = []


def _heal_inline_token(path: Path) -> bool:
    """Replace inline Telegram bot token with env reference. Returns True if healed."""
    if not path.exists():
        return False
    text = path.read_text()
    new_text = _TELEGRAM_TOKEN_RE.sub("${TELEGRAM_BOT_TOKEN}", text)
    # Also fix the full bot_token line pattern
    new_text = re.sub(
        r"(bot_token:\s*)\d{9,10}:AA[A-Za-z0-9_-]{33}",
        r"\1${TELEGRAM_BOT_TOKEN}",
        new_text,
    )
    if new_text != text:
        path.write_text(new_text)
        return True
    return False


def _check_symlink(symlink: Path, target: Path, label: str) -> None:
    if not symlink.exists():
        errors.append(f"CR-3: {label} symlink не найден: {symlink}")
        return
    if symlink.is_symlink():
        resolved = symlink.resolve()
        if not resolved.exists():
            errors.append(f"CR-3: {label} symlink указывает на несуществующий файл: {resolved}")
    elif not target.exists():
        errors.append(f"CR-3: {label} target не найден: {target}")


def check_cr1_no_inline_secrets() -> None:
    """CR-1: Нет inline secrets. Self-healing: патчит config.yaml и .bak если найден токен."""
    for path in [ZERA_CONFIG, ZERA_CONFIG_BAK]:
        if not path.exists():
            continue
        text = path.read_text()
        has_secret = any(pat.search(text) for pat, _ in INLINE_SECRET_PATTERNS)
        if has_secret:
            if _heal_inline_token(path):
                healed.append(f"CR-1: Исправлен inline token в {path.name}")
                # Re-read after healing to verify
                text = path.read_text()
                if any(pat.search(text) for pat, _ in INLINE_SECRET_PATTERNS):
                    errors.append(f"CR-1: Inline secret остался в {path.name} после исправления")
            else:
                errors.append(f"CR-1: Найден inline secret в {path.name} (не удалось исправить)")

    # Verify after healing
    if ZERA_CONFIG.exists():
        text = ZERA_CONFIG.read_text()
        for pat, name in INLINE_SECRET_PATTERNS:
            if pat.search(text):
                errors.append(f"CR-1: Inline secret ({name}) остался после попытки исправления")
        if "bot_token: ${TELEGRAM_BOT_TOKEN}" not in text:
            errors.append("CR-1: bot_token не использует env-ссылку ${TELEGRAM_BOT_TOKEN}")


def check_cr2_workspace_consistency() -> None:
    if ZERA_CONFIG.exists():
        text = ZERA_CONFIG.read_text()
        if f"cwd: {CANONICAL_WORKSPACE}" not in text:
            errors.append(f"CR-2: profiles/zera/config.yaml cwd != {CANONICAL_WORKSPACE}")
        if f"project_root: {CANONICAL_WORKSPACE}" not in text:
            errors.append(f"CR-2: profiles/zera/config.yaml project_root != {CANONICAL_WORKSPACE}")

    if ZERA_SOUL.exists():
        soul_text = ZERA_SOUL.read_text()
        if "antigravity-core-v5-refactor" in soul_text:
            errors.append("CR-2: SOUL.md содержит устаревший путь antigravity-core-v5-refactor")
        if CANONICAL_WORKSPACE not in soul_text:
            warnings.append(f"CR-2: SOUL.md не упоминает canonical workspace {CANONICAL_WORKSPACE}")

    if ROOT_CONFIG.exists():
        root_text = ROOT_CONFIG.read_text()
        if "workspace:" in root_text and CANONICAL_WORKSPACE not in root_text:
            warnings.append(f"CR-2: root config.yaml workspace не указывает на {CANONICAL_WORKSPACE}")


def check_cr3_evolution_unblocked() -> None:
    if not BETA_CONFIG.exists():
        errors.append(f"CR-3: zera-beta profile не найден: {BETA_CONFIG}")
    else:
        beta_text = BETA_CONFIG.read_text()
        if "memory_enabled: false" not in beta_text:
            errors.append("CR-3: zera-beta должен иметь memory_enabled: false")
        if "max_turns: 30" not in beta_text:
            warnings.append("CR-3: zera-beta max_turns должен быть 30 (sandbox limit)")

    _check_symlink(SCOUT_SYMLINK, SCOUT_TARGET, "scout_daemon.py")
    _check_symlink(BETA_MGR_SYMLINK, BETA_MGR_TARGET, "beta_manager.py")

    if not TASK_OUTCOMES.exists():
        errors.append(f"CR-3: task_outcomes.jsonl не найден: {TASK_OUTCOMES}")


def main() -> int:
    check_cr1_no_inline_secrets()
    check_cr2_workspace_consistency()
    check_cr3_evolution_unblocked()

    result = {
        "status": "ok" if not errors else "error",
        "healed": healed,
        "errors": errors,
        "warnings": warnings,
        "checks": {
            "CR-1 no_inline_secrets": "PASS" if not any("CR-1" in e for e in errors) else "FAIL",
            "CR-2 workspace_consistency": "PASS" if not any("CR-2" in e for e in errors) else "FAIL",
            "CR-3 evolution_unblocked": "PASS" if not any("CR-3" in e for e in errors) else "FAIL",
        },
    }

    print(json.dumps(result, ensure_ascii=False, indent=2))
    return 0 if not errors else 1


if __name__ == "__main__":
    raise SystemExit(main())
