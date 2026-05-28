# Реестр установленных навыков и правил (Installed Skills & Rules) — Genesis v1 🧬⚡

> **Примечание**: Этот файл автоматически ведется и верифицируется в рамках воркфлоу `/genesis` и `/skill-install` для фиксации окружения исполнения.

---

## 🎯 Активные Правила (Installed Rules)

Установлены канонические слои правил управления:

1.  **L2 Core Rules:**
    *   [`01_WORKSPACE_OPS`](file:///Users/user/antigravity-core/configs/rules/01_WORKSPACE_OPS.md) — Правила сессии, размещения файлов, структура папок и действия при сбоях.
2.  **L3 Tech Standards:**
    *   [`02_TECH_STANDARDS`](file:///Users/user/antigravity-core/configs/rules/02_TECH_STANDARDS.md) — Технический стек по умолчанию, стандарты UI (Premium Design DNA) и базовый DoD.
    *   [`06_OPERATING_POLICIES`](file:///Users/user/antigravity-core/configs/rules/06_OPERATING_POLICIES.md) — Специфические регламенты, пре-коммит гейты для C1-C5 и протоколы использования MCP.
3.  **L4 Protocols:**
    *   [`04_SKILLS_PROTOCOL`](file:///Users/user/antigravity-core/configs/rules/04_SKILLS_PROTOCOL.md) — Порядок публикации, инвентаризации и активации навыков.

---

## 🎯 Активные Навыки (Installed Skills)

Следующие навыки опубликованы в директорию `.agent/skills/` и готовы к использованию агентами:

### 🔧 Системные суперсилы (Superpowers)
- **`systematic-debugging`** — Систематический поиск багов, воспроизведение ошибок и TDD-отладка.
- **`writing-plans`** — Проектирование планов реализации сложных задач C2+.
- **`executing-plans`** — Изолированное пошаговое выполнение утвержденных планов.
- **`verification-before-completion`** — Всесторонний запуск quality gates перед объявлением задачи выполненной.
- **`git-guardrails`** — Защитные барьеры и блокировка опасных git-команд.

### 🧩 Доменные навыки (Domain Skills)
- **`design-system-architect`** — Управление дизайн-токенами, темами и page-level overrides.
- **`ui-premium`** — Реализация премиальных интерфейсов на базе CSS-переменных.

---

## 🧪 Валидация Окружения
Все установленные правила и навыки успешно проиндексированы скриптом инвентаризации:
```bash
python3 scripts/audit/repo_inventory.py
```
Счетчики обновлены, и целостность путей подтверждена Docs-as-Code Master Validator.
