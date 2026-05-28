# Changelog - Genesis v1 (Docs-as-Code Control Plane)

> Этот файл записывает изменения и эволюцию архитектурной версии v1 в соответствии с протоколом /genesis.

---

## 2026-05-28 - Initialization (Phase 0 & Phase 1 Complete)

- **[ADD]** Создана каноническая папка архитектуры `genesis/v1/`.
- **[ADD]** Запущен и внедрен контур инвентаризации Фазы 0: `repo_inventory.py`, `find_broken_doc_links.py`, `find_deprecated_refs.py`, `validate_adr_names.py`.
- **[ADD]** Сгенерирован первый реальный снимок репозитория в `docs/reports/repo_state_snapshot.json` и `repo_state_snapshot.md`.
- **[ADD]** Развернут мастер-валидатор Фазы 1 `validate_docs_contracts.py` с авто-обновлением счетчиков в `README.md`.
- **[ADD]** Созданы канонические руководства `AGENT_ONBOARDING.md` и `DEFINITION_OF_DONE.md`.
- **[ADD]** Исправлены все битые и некорректные относительные пути в `README.md` и `configs/agents/AGENTS.md`.
- **[ADD]** Внедрена концептуальная модель `concept_model.json`, PRD `01_PRD.md` и обзор архитектуры `02_ARCHITECTURE_OVERVIEW.md`.

## 2026-05-28 - Control Plane Evolution (Phase 2 Complete)

- **[ADD]** Созданы 8 канонических документов Фазы 2 в `genesis/v1/` (`08_PHASE2_CONTROL_PLANE_EVOLUTION.md` по `15_RISK_REGISTER.md`).
- **[ADD]** Создан машиночитаемый слой контрактов `genesis/v1/contracts/` (`registry.yaml` и 5 JSON-схем к нему).
- **[ADD]** Разработаны 5 специализированных Python-валидаторов в `scripts/validation/` (`validate_contract_registry.py` по `validate_release_readiness.py`).
- **[ADD]** Построен и внедрен единый мастер-валидатор `scripts/validation/validate_control_plane.py`, объединяющий проверки Фаз 0, 1 и 2.
- **[MODIFY]** Обновлен Quick Start в `README.md` с переходом на единый `validate_control_plane.py`.
- **[MODIFY]** Обновлен статус и метаданные в протоколе `configs/agents/AGENTS.md`.

