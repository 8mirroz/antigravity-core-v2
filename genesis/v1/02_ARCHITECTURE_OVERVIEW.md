# Обзор Архитектуры Решения (System Architecture Overview) — Docs-as-Code 🧬⚡

Этот документ описывает декомпозицию систем, архитектурные слои и физическую файловую структуру контура Docs-as-Code Control Plane.

---

## 1. Декомпозиция Систем и Границы (System Decomposition)

Контур самопроверки документации делится на 4 изолированные подсистемы с жесткими границами:

```
┌─────────────────────────────────────────────────────────────┐
│                  Docs-as-Code Control Plane                 │
│                                                             │
│   ┌───────────────┐                  ┌──────────────────┐   │
│   │  REPO AUDIT   │                  │   LINK CLEANER   │   │
│   │  (Inventory)  ├─────────────────►│ (Regex + Blocks  │   │
│   │               │                  │    Stripper)     │   │
│   └───────┬───────┘                  └────────┬─────────┘   │
│           │                                   │             │
│           ▼                                   ▼             │
│   ┌───────────────┐                  ┌──────────────────┐   │
│   │ SYNC ENGINE   │                  │   QUALITY GATE   │   │
│   │ (README.md    │◄─────────────────┤   (Master CLI    │   │
│   │   Updater)    │                  │    exit 1/0)     │   │
│   └───────────────┘                  └──────────────────┘   │
└─────────────────────────────────────────────────────────────┘
```

1.  **Repo Audit System (Инвентаризация):** Сканирует директории платформы, генерирует детерминированный JSON/Markdown снимок. Физический корень: `scripts/audit/repo_inventory.py`.
2.  **Link Cleaner & Parser System (Валидация ссылок):** Очищает Markdown-файлы от многострочного и инлайнового кода во избежание ложноположительных срабатываний, после чего проверяет ссылки. Физический корень: `scripts/audit/find_broken_doc_links.py`.
3.  **Sync Engine (Синхронизация README):** Ищет строку статистики в `README.md` и переписывает её на основе актуального снимка инвентаря.
4.  **Quality Gate System (Мастер-валидатор):** Координирует выполнение всех подсистем, проверяет имена ADR и блокирует сборку при любых сбоях. Физический корень: `scripts/validation/validate_docs_contracts.py`.

---

## 🌳 Физическая Структура Проекта (Project Tree)

Все управляющие файлы Фазы 0 и Фазы 1 размещены строго в соответствии с системной иерархией репозитория:

```text
antigravity-core/
├── genesis/v1/                   # Архитектурные спецификации v1
│   ├── 00_MANIFEST.md            # Манифест версии v1
│   ├── 01_PRD.md                 # Требования к продукту
│   ├── 02_ARCHITECTURE_OVERVIEW.md # Текущий обзор архитектуры
│   ├── concept_model.json        # Концептуальная доменная модель
│   ├── 03_ADR/
│   │   └── ADR_001_TECH_STACK.md # Обоснование выбора стека
│   └── 07_INSTALLED_SKILLS.md    # Установленные навыки
│
├── scripts/
│   ├── audit/
│   │   ├── repo_inventory.py     # Инвентаризация активных ресурсов
│   │   ├── find_broken_doc_links.py # Валидатор связности Markdown
│   │   ├── find_deprecated_refs.py  # Сканер deprecated упоминаний
│   │   └── validate_adr_names.py # Валидатор имен ADR
│   │
│   └── validation/
│       └── validate_docs_contracts.py # Мастер-валидаторDocs-as-Code
│
└── docs/
    ├── AGENT_ONBOARDING.md       # Канонический онбординг агентов
    ├── checklists/
    │   └── DEFINITION_OF_DONE.md # Канонический DoD стандарт
    ├── architecture/
    │   └── control_plane_map.md  # Карта контуров управления
    │
    ├── adr/
    │   └── adr-index.md          # Канонический реестр ADR
    │
    └── reports/
        ├── repo_state_snapshot.json # Текущий снимок состояния FS
        └── repo_state_snapshot.md   # Markdown-отчет инвентаря
```
