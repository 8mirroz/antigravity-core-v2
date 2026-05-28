# Матрица Трассируемости (Phase 2 — Traceability Matrix) 🧬🔗

**Дата**: 2026-05-28  
**Статус**: Действующий  

---

## 🎯 Введение

Матрица трассируемости связывает требования PRD ([01_PRD.md](file:///Users/user/antigravity-core/genesis/v1/01_PRD.md)), архитектурные решения (ADR), кодовые компоненты (валидаторы и конфиги) и механизмы их проверки. Это гарантирует, что ни одно требование не останется без реализации и проверки, а также предотвращает дрейф функционала.

---

## 🗺️ Таблица трассируемости требований

| ID Требования | Название требования | Компонент реализации | Ссылки на код / документы | Метод верификации | Статус |
|---|---|---|---|---|---|
| **REQ-001** | Автоматический аудит ресурсов | `repo_inventory.py` | [repo_inventory.py](file:///Users/user/antigravity-core/scripts/audit/repo_inventory.py) | Авто-проверка выходного JSON | ✅ Выполнено |
| **REQ-002** | Валидация локальных связей | `find_broken_doc_links.py` | [find_broken_doc_links.py](file:///Users/user/antigravity-core/scripts/audit/find_broken_doc_links.py) | Проверка ссылок по всему репозиторию | ✅ Выполнено |
| **REQ-003** | Исключение стороннего шума | Исключения в регулярных выражениях | [find_broken_doc_links.py](file:///Users/user/antigravity-core/scripts/audit/find_broken_doc_links.py#L40-L55) | Тесты на игнорирование sandbox/venv | ✅ Выполнено |
| **REQ-004** | Авто-синхронизация README | `validate_docs_contracts.py` | [validate_docs_contracts.py](file:///Users/user/antigravity-core/scripts/validation/validate_docs_contracts.py) | Сравнение контрольных сумм и счетчиков | ✅ Выполнено |
| **REQ-005** | Стандартизация именования ADR | `validate_adr_names.py` | [validate_adr_names.py](file:///Users/user/antigravity-core/scripts/audit/validate_adr_names.py) | Проверка регистра и формата имен файлов | ✅ Выполнено |
| **REQ-006** | Защитный барьер сборки | Мастер-валидатор | [validate_control_plane.py](file:///Users/user/antigravity-core/scripts/validation/validate_control_plane.py) | Код возврата `exit 0` / `exit 1` | ⚡ В процессе |
| **REQ-007** | Машиночитаемые схемы контрактов | JSON Schema & YAML registry | [registry.yaml](file:///Users/user/antigravity-core/genesis/v1/contracts/registry.yaml) | Валидация схем по JSON Schema | ⚡ В процессе |
| **REQ-008** | Контроль целостности Genesis | Валидатор полноты файлов | [validate_genesis_completeness.py](file:///Users/user/antigravity-core/scripts/validation/validate_genesis_completeness.py) | Автоматический скан папки `genesis/v1/` | ⚡ В процессе |
| **REQ-009** | Предотвращение дрейфа архитектуры | Валидатор дрейфа | [validate_architecture_drift.py](file:///Users/user/antigravity-core/scripts/validation/validate_architecture_drift.py) | Парсинг и сравнение `README.md` и `AGENTS.md` | ⚡ В процессе |
| **REQ-010** | Оценка готовности к релизу | Валидатор готовности | [validate_release_readiness.py](file:///Users/user/antigravity-core/scripts/validation/validate_release_readiness.py) | Проверка по чек-листу готовности релиза | ⚡ В процессе |

---

## 🔍 Трассировка задач к исполняемым скриптам

Для полной верификации всей матрицы используется мастер-валидатор [validate_control_plane.py](file:///Users/user/antigravity-core/scripts/validation/validate_control_plane.py). Он запускает все вышеописанные валидаторы последовательно и формирует консольный отчет о покрытии требований.
