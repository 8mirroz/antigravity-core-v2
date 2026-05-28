# Genesis v1 - Version Manifest (Docs-as-Code Control Plane) 🧬⚡

**Date**: 2026-05-28
**Status**: Active
**Previous**: None (v1 Initial Architecture)

---

## 🎯 Version Goals
Построение и внедрение **первого канонического контура самопроверки документации (Docs-as-Code)** для платформы Antigravity Core. Цель контура — исключить расхождения статистики, битых путей и устаревших ссылок при любых сессиях и самообновлениях агента Zera.

---

## 📝 Major Changes
- [ADD] Создан скрипт автоматической инвентаризации репозитория (`scripts/audit/repo_inventory.py`).
- [ADD] Создан скрипт рекурсивной валидации путей локальных ссылок в markdown (`scripts/audit/find_broken_doc_links.py`).
- [ADD] Внедрен валидатор имен ADR на соответствие стандарту lowercase-hyphenated (`scripts/audit/validate_adr_names.py`).
- [ADD] Построен мастер-валидаторDocs-as-Code с авто-обновлением счетчиков в `README.md` (`scripts/validation/validate_docs_contracts.py`).
- [ADD] Созданы канонические онбординг (`docs/AGENT_ONBOARDING.md`) и DoD (`docs/checklists/DEFINITION_OF_DONE.md`) стандарты.
- [ADD] Опубликована архитектурная карта контуров (`docs/architecture/control_plane_map.md`) и центральный реестр решений (`docs/adr/adr-index.md`).

---

## 📑 Doc Checklist (Genesis v1 & v1.1)
- [x] 00_MANIFEST.md (This file)
- [x] concept_model.json
- [x] 01_PRD.md
- [x] 02_ARCHITECTURE_OVERVIEW.md
- [x] 03_ADR/ADR_001_TECH_STACK.md
- [x] 05_TASKS.md (Phase 3 WBS Tasks Blueprint)
- [x] 06_CHANGELOG.md
- [x] 07_INSTALLED_SKILLS.md
- [x] 08_PHASE2_CONTROL_PLANE_EVOLUTION.md
- [x] 09_TRACEABILITY_MATRIX.md
- [x] 10_QUALITY_GATES.md
- [x] 11_AGENT_ORCHESTRATION.md
- [x] 12_MEMORY_POLICY.md
- [x] 13_RELEASE_PROTOCOL.md
- [x] 14_ROADMAP.md
- [x] 15_RISK_REGISTER.md
