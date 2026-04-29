# 🛡️ Immunity Report: Import Path Healing (v5 Refactor)

## 📌 Ошибка
Импорты модулей `profile_manager`, `agent_os.*` и `swarmctl` ломались в IDE и (в случае `profile_manager`) в рантайме `agent_runtime.py`.

## 🔍 Причина
1. **Неверная логика пути**: В `agent_runtime.py` использовался `sys.path.insert` с 4 уровнями `parent`, что в структуре Mono-repo указывало на `repos/packages/scripts` вместо `repos/packages/agent-os/scripts`.
2. **Library in Scripts**: Модули `profile_manager.py` и `swarmctl.py` использовались как библиотеки, но находились в папке `scripts/`, что затрудняло статический анализ.
3. **Относительные пути в скриптах**: Скрипты инфраструктуры (напр. `verify_v4_intel.py`) использовали простые строки путей в `sys.path.append`, что зависело от CWD.

## 💊 Решение
1. **Рефакторинг**: `profile_manager.py` перенесен в `src/agent_os/profile_manager.py`. В `agent_runtime.py` теперь используется стандартный относительный импорт `from .profile_manager import ProfileManager`.
2. **Робастные пути**: Скрипты обновлены на использование `Path(__file__).resolve().parents[N]` для надежного вычисления `ROOT` и добавления `src` в `sys.path`.
3. **Статический анализ**: Для IDE рекомендуется добавить `repos/packages/agent-os/src` в `PYTHONPATH` или настройки анализа (напр. `.vscode/settings.json`).

## ✅ Проверка
- `python3 repos/packages/agent-os/tests/test_agent_runtime_dispatch.py` -> PASSED (6 tests)
- `python3 scripts/verify_v4_intel.py` -> OK (Intelligence modules verified)
- `python3 scripts/drift_check.py` -> OK (Runtime functional)
