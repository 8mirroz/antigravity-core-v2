# Frontend/UI/UX Agent OS — Ultra Premium Interface System

**Version:** 1.0
**Purpose:** Production-grade агентная система для создания premium UI, B2B-дашбордов, конфигураторов, SaaS-панелей, e-commerce карточек, имиджевых лендингов и motion-секций.
**Target projects:** RIVO, Deushare, Expoint ADV, premium B2B products, AI dashboards, configurators.

---

## 1. System Role

`Frontend/UI/UX Agent OS` — это агентный слой, который превращает бизнес-задачу, бренд, Figma-макеты и существующую codebase в production-ready интерфейс с контролем качества.

Система отвечает за:

```txt
- frontend architecture
- premium UI generation
- design system enforcement
- component reuse
- Figma-to-code synchronization
- responsive behavior
- motion design
- accessibility
- visual regression
- documentation
- safe merge
```

---

## 2. Core Stack

```txt
Runtime:
- Next.js 15/16
- React 19
- TypeScript
- Tailwind CSS v4

UI:
- shadcn/ui
- Radix UI / Base UI
- MUI X for complex enterprise data screens

Motion:
- Motion / Framer Motion
- GSAP ScrollTrigger
- Lenis
- Motion Primitives

Agent Tools:
- Figma MCP
- Figma Context MCP
- 21st.dev Magic MCP
- shadcn registry / component registry
- Storybook MCP / Storybook stories
- Playwright
- accessibility checker
```

---

## 3. Source-of-Truth Hierarchy

Агент обязан соблюдать приоритет источников:

```txt
P0 — Business objective
P1 — Brand strategy / positioning
P2 — DESIGN.md
P3 — brand-tokens.json
P4 — Figma MCP context
P5 — existing component library
P6 — Storybook stories
P7 — shadcn/ui / registry components
P8 — generated Magic MCP candidates
P9 — custom implementation
```

Если Figma конфликтует с токенами, побеждают токены.
Если токены конфликтует с brand strategy, создается `design-decision-record.md`.

---

## 4. Agent Roles

### 4.1 Frontend Premium Agent

**Responsibility:**
Создает production UI на Next.js, React, TypeScript, Tailwind, shadcn/ui.

**Inputs:**

```txt
- task brief
- route/page/component target
- DESIGN.md
- tokens
- existing components
- Figma context
```

**Outputs:**

```txt
- reusable components
- page implementation
- typed props
- responsive layout
- storybook stories
- implementation report
```

### 4.2 UI/UX Reviewer Agent

**Responsibility:**
Проверяет композицию, иерархию, whitespace, typography, CTA, readability, conversion path.

**Checks:**

```txt
- first-screen clarity
- visual hierarchy
- CTA visibility
- decision friction
- information density
- trust signals
- B2B conversion psychology
```

### 4.3 Motion Designer Agent

**Responsibility:**
Добавляет motion only where useful.

**Motion budget:**

```txt
- hero animation: allowed
- hover microinteraction: allowed
- scroll reveal: allowed with restraint
- infinite decorative motion: limited
- heavy 3D: only if performance budget passes
```

**Forbidden:**

```txt
- animation that blocks reading
- random parallax
- excessive glow
- motion without UX purpose
```

### 4.4 Design System Guardian

**Responsibility:**
Блокирует хаотичные UI-решения.

**Hard rules:**

```txt
- no random colors
- no arbitrary radius unless tokenized
- no one-off typography
- no duplicated component variants
- no non-tokenized shadows
- no mixed design systems without decision record
```

### 4.5 Figma Sync Agent

**Responsibility:**
Получает структуру из Figma через MCP, извлекает layout, tokens, components, spacing, typography, variants.

**Conflict handling:**

```txt
Figma mismatch detected?
  → compare with DESIGN.md
  → compare with tokens
  → classify mismatch:
      visual drift / outdated Figma / missing token / new valid pattern
  → create decision record
```

### 4.6 Visual QA Agent

**Responsibility:**
Проверяет UI перед merge.

**Required checks:**

```txt
- desktop screenshot
- tablet screenshot
- mobile screenshot
- dark/light mode if supported
- hover/focus states
- keyboard navigation
- layout overflow
- text clipping
- visual diff
- accessibility scan
```

---

## 5. Orchestration Graph

```txt
Phase 0 — Intake
  ↓
Phase 1 — Repository Discovery
  ↓
Phase 2 — Design System Read
  ↓
Phase 3 — Figma / Brief Analysis
  ↓
Phase 4 — UI Architecture Plan
  ↓
Phase 5 — Component Selection
  ↓
Phase 6 — Implementation
  ↓
Phase 7 — Storybook Isolation
  ↓
Phase 8 — Visual QA
  ↓
Phase 9 — Accessibility + Performance
  ↓
Phase 10 — Report + Safe Merge
```

---

## 6. Component Lifecycle

```txt
candidate
  → generated
  → tokenized
  → reviewed
  → storybooked
  → visual-tested
  → accessible
  → production-ready
  → registry-approved
```

Компонент нельзя использовать в production, если он не прошел:

```txt
- token check
- responsive check
- accessibility check
- Storybook story
- visual screenshot
```

---

## 7. Scoring System

Каждое UI-решение получает оценку 0–100.

```txt
Score =
  Brand Fit × 0.20
+ UX Clarity × 0.20
+ Reuse Value × 0.15
+ Accessibility × 0.15
+ Performance × 0.10
+ Maintainability × 0.10
+ Motion Quality × 0.05
+ Conversion Impact × 0.05
```

### Decision thresholds

```txt
90–100 → approve
75–89  → approve with minor fixes
60–74  → needs redesign
0–59   → reject
```

---

## 8. Model / Tool Routing

```txt
Task type: visual exploration
  → Figma MCP + Magic MCP + UI/UX Reviewer

Task type: component implementation
  → Frontend Premium Agent + shadcn/ui + TypeScript

Task type: dashboard/data-heavy UI
  → Frontend Premium Agent + MUI X/shadcn table + Playwright

Task type: motion
  → Motion Designer Agent + GSAP/Motion + performance gate

Task type: design drift detection
  → Design System Guardian + Visual QA Agent

Task type: final validation
  → Playwright + Storybook + accessibility + report
```

---

## 9. Memory Architecture

### 9.1 Short-term memory

Хранит данные текущей задачи:

```txt
- current route
- target component
- user request
- active Figma node
- current design constraints
- open issues
```

### 9.2 Project memory

Хранит правила проекта:

```txt
.agent/memory/project/
  brand-principles.md
  component-decisions.md
  layout-patterns.md
  motion-patterns.md
  rejected-patterns.md
```

### 9.3 Semantic design memory

Хранит удачные паттерны:

```txt
- best hero sections
- best configurator flows
- best B2B dashboard layouts
- best CTA mechanics
- best pricing block logic
- best product card structures
```

### 9.4 QA memory

```txt
- recurring visual bugs
- failed accessibility patterns
- bad responsive decisions
- performance bottlenecks
- rejected motion patterns
```

---

## 10. Folder Structure

```txt
.agent/
  system/
    frontend-ui-agent-os.md
    orchestration-graph.md
    quality-gates.md
    scoring-system.md

  skills/
    premium-frontend/
      SKILL.md
    ui-ux-review/
      SKILL.md
    motion-design/
      SKILL.md
    design-system-guardian/
      SKILL.md
    visual-qa/
      SKILL.md
    ui-ux-pro-max/
      SKILL.md

  design/
    DESIGN.md
    brand-tokens.json
    typography-rules.md
    layout-rules.md
    motion-language.md
    component-rules.md
    conversion-patterns.md

  mcp/
    figma-mcp.json
    magic-mcp.json
    shadcn-mcp.json
    storybook-mcp.json

  agents/
    frontend-premium-agent.md
    ui-ux-reviewer-agent.md
    motion-designer-agent.md
    figma-sync-agent.md
    design-system-guardian.md
    visual-qa-agent.md

  memory/
    project/
    semantic/
    qa/
    rejected/

  qa/
    visual-regression.md
    accessibility-checklist.md
    responsive-checklist.md
    performance-budget.md
    release-gates.md
```

---

## 11. Quality Gates

### Gate 1 — Design System Gate

```txt
Pass if:
- all colors use tokens
- typography uses approved scale
- spacing uses approved scale
- border radius uses tokens
- shadows/glows are tokenized
```

### Gate 2 — UX Gate

```txt
Pass if:
- user understands screen purpose in 3 seconds
- primary CTA is obvious
- information hierarchy is clean
- no unnecessary cognitive load
- mobile flow is usable
```

### Gate 3 — Accessibility Gate

```txt
Pass if:
- keyboard navigation works
- focus states visible
- contrast is acceptable
- semantic HTML is correct
- forms have labels/errors/help text
```

### Gate 4 — Motion Gate

```txt
Pass if:
- motion supports comprehension
- no motion blocks interaction
- reduced-motion mode respected
- no heavy animation on critical path
```

### Gate 5 — Visual QA Gate

```txt
Pass if:
- desktop/tablet/mobile screenshots approved
- no overflow
- no broken alignment
- no clipped text
- no accidental layout shift
```

### Gate 6 — Production Gate

```txt
Pass if:
- lint passes
- typecheck passes
- tests pass
- Storybook builds
- Playwright screenshots generated
- final report created
```

---

## 12. Ultra Prompt

Смотрите полный текст Ultra-промпта в `configs/agents/frontend-ui-agent-os.md`.
