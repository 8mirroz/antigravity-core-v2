# ADR 009: GASS Phase 0 — Contracts and deterministic planning only

## Статус
Accepted (2026-07-29)

## Контекст (Context)

В рамках GASS (Godot Asset Supply System) как части antigravity-core возникла необходимость автоматизированной генерации Godot 4 ресурсов из "processed assets".

**Проблемы до этого:**
- Ручное создание `.tres`, `.import`, SpriteFrames и custom Resource (GemResource и др.) для сотен ассетов.
- Отсутствие единой стратегии для headless CI (`godot --headless --import`).
- Сильная связанность и дублирование при добавлении новых custom resources.
- Нет инкрементальности и контрактов → проблемы при 10x росте количества ассетов.
- Риск ошибок формата Godot (UID, nested ресурсы, точный синтаксис .tres).

**Входные требования (из запроса пользователя + исследование):**
- Вход: директория processed assets + sidecar `.meta.yaml`.
- Выход: корректные `.import` + `.tres` (в т.ч. custom классы).
- Полная расширяемость (registry handlers + YAML config).
- Оптимизация под headless Godot 4.
- Соответствие существующим паттернам antigravity (contracts, ABC registry, минимализм, валидация).

Исследование форматов Godot 4 (`.import` как INI ConfigFile, `.tres` с `[gd_resource]`, `ExtResource`, `script_class`) и Python-инструментов (`godot-parser`, ResourceSaver через CLI) привело к гибридному подходу.

## Решение (Decision)

Release scope is deliberately restricted to Phase 0: typed contracts, schema
validation, fixtures, and deterministic, non-mutating placement planning. No
importer, writer, download, extraction, registry mutation, Godot bridge, or
console entry point is implemented or promised by this release.

The following is an architectural direction for later approved phases, not a
description of shipped behavior:

Создать отдельный Python-пакет `gass-godot-importer` (в `repos/packages/`) со следующей архитектурой:

1. **Строгие контракты** (`contracts.py`): `ProcessedAsset`, `GodotResourceSpec`, `ImportParams`, `GenerationResult` + `from_dict` валидация.
2. **Config-backed Registry of Handlers** (по аналогии с `RuntimeRegistry` и `runtime_providers`):
   - `GodotResourceHandler` (ABC)
   - Регистрация через YAML (`importer_handlers.yaml` / `importer.yaml`)
   - `parity_report`, enable/disable, graceful fallback.
3. **Sidecar-first вход** (`.meta.yaml` рядом с файлами) + schema validation (лёгкая на PyYAML + опционально jsonschema).
4. **Гибридная генерация**:
   - `.import` — всегда через `configparser` (полный контроль).
   - `.tres` — pure Python writer по умолчанию + опциональный `godot --headless --script` для сложных случаев и стабилизации UID.
5. **Инкрементальность** через manifest (content hash + last_modified).
6. **Headless-first**: 0 GUI-зависимостей. `GodotCLI` wrapper только как опциональный валидатор.

**Ключевые файлы и границы** (см. полный Implementation Plan):
- `contracts.py`, `registry.py`, `handlers/base.py + custom_resource.py` (GemResource как эталон)
- `writers/import_writer.py`, `tres_writer.py`
- `discovery.py`, `orchestrator.py`, `godot_cli.py`
- `schemas/asset_meta.schema.yaml`

**Примеры из плана (GemResource + SpriteFrames)** зафиксированы как часть контрактов и тестовых фикстур.

## Последствия (Consequences)

**Положительные:**
- Чёткие компонентные границы (Importer ≠ upstream processor; Python generation ≠ Godot runtime).
- Высокая расширяемость: новый custom resource = <50 LOC handler + 1 запись в YAML.
- Deterministic planning with no mutable side effects in the release surface.
- Готовность к 10x (параллелизм, инкремент, streaming-ready).
- Соответствие всем существующим паттернам antigravity-core.
- Headless CI friendly (Docker + `godot --headless --import`).

**Отрицательные (компромиссы):**
- The importer/write path remains unavailable until a separately reviewed phase.

**Риски и mitigation:**
- Изменения формата Godot → version pinning + property-based тесты + "reimport recommended" предупреждения + реальные headless smoke в CI.
- UID дрейф → всегда рекомендовать запуск `--import` после генерации; placeholder UIDs в .tres.
- Сложные custom → hybrid writer + примеры GemResource как референс.

## Альтернативы (Alternatives Considered)

1. **Генерация исключительно внутри Godot (GDScript + @tool + ResourceSaver)** — Отклонено. Нарушает требование внешнего Python-пайплайна, сложнее headless CI orchestration, хуже интеграция с остальной antigravity-инфраструктурой.
2. **Только godot-parser** — Отклонено как обязательная зависимость. Используем как optional extra.
3. **Полностью ручные строковые шаблоны без контрактов** — Отклонено (нарушение zero-hallucination и reversibility).
4. **EditorImportPlugin внутри Godot проекта** — Будущая фаза. Сейчас — внешний генератор для build pipeline.
5. **Entry points / setuptools plugins** — Отложено на v2 (усложняет, увеличивает deps). Пока — явный YAML + builtin map.

**Phase 0 approach** keeps the release honest: it exposes only evidence-backed
contracts and plans, with no hidden mutation fallback.

## Связанные документы
- Implementation Plan (полная версия с Mermaid-диаграммами, фазами, примерами кода и .meta.yaml)
- `repos/packages/gass-godot-importer/` (Phase 0 contracts and schemas)
- `repos/packages/gass-core/` (Phase 0 placement plan)
- ADR_TEMPLATE.md

---

*Решение принято после исследования Godot 4 форматов, анализа паттернов antigravity-core (RuntimeRegistry, contracts, plugin manifest) и явного согласования плана с пользователем.*
