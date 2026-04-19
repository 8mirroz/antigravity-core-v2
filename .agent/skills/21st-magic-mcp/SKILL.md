---
name: 21st-magic-mcp
description: Use 21st.dev Magic as an MCP server to generate multiple high-quality UI variations (components/sections) with Antigravity Design DNA constraints.
---

# 21st Magic (MCP)

## When to use
- Быстро нагенерировать **3–5 качественных UI-вариантов** (hero/sections/components) и выбрать лучший.
- Дизайн-эксплорация: композиция, иерархия, micro-interactions, анимации.
- Улучшение существующего UI: “make it premium”, “glass + depth”, “better typography”.

## Prereqs
- В окружении задан `MAGIC21ST_API_KEY`.
- MCP server `magic21st` доступен в клиенте (в Antigravity это подключается через `configs/tooling/mcpServers/magic21st.json` и bootstrap).

Внутреннее соответствие env:
- `MAGIC21ST_API_KEY` (Antigravity) → `API_KEY` (для `@21st-dev/magic`)

## Usage pattern (prompting)
Всегда задавай рамки, иначе качество расплывётся:
- **Stack**: React 19 + Next.js (App Router) или Vite (уточни), TypeScript.
- **Design DNA**: dark by default, glassmorphism, layered depth, subtle gradients, premium typography (Inter/Outfit/Roboto), meaningful motion.
- **Constraints**: без лишних зависимостей, без “tutorial template”, без клипарта.
- **Output**: попроси 3–5 вариантов + краткое сравнение trade-offs (что лучше для конверсии/читабельности/мобилки).

Примеры запросов:
- “Generate 5 hero section variants for an AI design system page. Dark, glass, subtle gradient, Inter, focus-visible. Prefer CSS variables; avoid heavy Tailwind utility spam.”
- “Give 3 variants of a navigation bar: minimal, glass, and ‘bento’ style. Include responsive behavior and motion details.”

## Quality checklist (quick)
- Контраст и фокус состояния читаемы.
- Типографика: явная иерархия, не “всё одинаковое”.
- Мобилка: не ломается сетка, CTA виден выше фолда.
- Анимации: 150–300ms, без лишнего.

