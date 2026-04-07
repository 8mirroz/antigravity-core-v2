# Templates — Antigravity Starter Kit Catalog

Готовые шаблоны для быстрого старта проектов. Все шаблоны production-ready, minimal, opinionated.

## Каталог шаблонов

| Шаблон | Стек | Время до запуска | Сложность |
|--------|------|-----------------|-----------|
| `nextjs/` | Next.js 14 App Router + Tailwind + TypeScript | ~5 мин | C3 |
| `python-fastapi/` | FastAPI + SQLAlchemy + Pydantic v2 | ~3 мин | C3 |
| `telegram-bot/` | aiogram 3.x + pydantic-settings | ~2 мин | C3 |
| `cli-tool/` | Node.js + Commander + TypeScript | ~3 мин | C2 |
| `agent-skill/` | YAML + Markdown skill protocol | ~5 мин | C2 |
| `astro-static/` | Astro + MDX + TypeScript | ~5 мин | C3 |
| `design/` | CSS tokens + Tailwind preset | — | C1 |
| `adaptation/` | Session bootstrap + Pattern library | — | — |

---

## Система адаптации (`adaptation/`)

Ядро эффективности агентной системы. Читать перед каждой сессией.

```
adaptation/
├── ADAPTATION_SYSTEM.md      ← Архитектура и правила
├── session-bootstrap.yaml    ← Протокол инициализации сессии
├── readiness-score.schema.json ← Схема оценки готовности
├── pattern-library.yaml      ← Библиотека паттернов (P-SCAFFOLD, P-FIX, P-DESIGN...)
└── efficiency-dashboard.json ← Метрики эффективности
```

**Readiness Tiers:** R5 (90-100) → прямой старт | R3 (55-74) → загрузить KI | R1 (0-34) → стоп

---

## Design System (`design/`)

```
design/
├── base-theme.css            ← CSS tokens v2.0 (dark-first, glassmorphism)
├── tailwind.theme.preset.ts  ← Tailwind extension
└── antiq-v3/                 ← Audit report templates
```

**Ключевые токены:** `--ag-glass-bg`, `--ag-shadow-glow`, `--ag-color-primary`, `--ag-bg-base`

---

## Next.js Components (`nextjs/`)

```
nextjs/
├── components/
│   ├── ui/
│   │   ├── Button.tsx    ← CVA variants: default, outline, ghost, destructive
│   │   ├── Card.tsx      ← Variants: default, glass, elevated, outline
│   │   ├── Badge.tsx     ← Variants: default, success, warning, danger, muted
│   │   ├── Input.tsx     ← With label + error state
│   │   └── Dialog.tsx    ← Radix Dialog
│   └── layout/
│       └── PageLayout.tsx ← Dark bg, max-width, padding
├── hooks/
│   ├── useLocalStorage.ts
│   └── useToast.ts
└── lib/
    └── utils.ts          ← cn() helper
```

---

## Как использовать

```bash
# 1. Выбрать шаблон по типу проекта
# 2. Скопировать в sandbox/<project-slug>/
cp -r templates/python-fastapi/ sandbox/my-api/

# 3. Следовать README внутри шаблона
cat sandbox/my-api/README.md

# 4. После валидации → переместить в repos/
```

## Правила шаблонов

- Шаблоны ДОЛЖНЫ быть чистыми и минимальными
- Каждый шаблон ДОЛЖЕН иметь `README.md` и `.env.example`
- Бизнес-логика НЕ входит в шаблоны
- Шаблоны обновляются только после валидации в `sandbox/`
