---
created: 2026-04-08
source: /Users/user/projects/electromax/
type: project-config
tags: [project, agent-config, electromax]

# Project: electromax

## Agent Configs Found
- `/Users/user/projects/electromax/promptfoo/promptfooconfig.yaml` (      20 lines)
- `/Users/user/projects/electromax/QWEN.md` (     145 lines)
- `/Users/user/projects/electromax/pnpm-lock.yaml` (   16677 lines)
- `/Users/user/projects/electromax/.qwen/PROJECT_SUMMARY.md` (     177 lines)
- `/Users/user/projects/electromax/.claude/settings.local.json` (      17 lines)
- `/Users/user/projects/electromax/.agent` (? lines)
- `/Users/user/projects/electromax/AGENTS.md` (     146 lines)
- `/Users/user/projects/electromax/.vscode/settings.json` (       3 lines)
- `/Users/user/projects/electromax/CLAUDE.md` (      66 lines)
- `/Users/user/projects/electromax/pnpm-workspace.yaml` (       3 lines)

## Key Files Content

### /Users/user/projects/electromax/CLAUDE.md
```
# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project Overview

Electromax — a Russian-language (lang="ru") Next.js website for a Moscow-based engineering/security systems company. Built with Next.js 16 (App Router), React 19, TypeScript (strict), Tailwind CSS v4, and pnpm.

## Commands

| Command                  | Purpose                                                    |
| ------------------------ | ---------------------------------------------------------- |
| `pnpm dev`               | Dev server                                                 |
| `pnpm build`             | Production build                                           |
| `pnpm lint`              | ESLint (flat config)                                       |
| `pnpm format`            | Prettier                                                   |
| `pnpm test`              | Vitest unit tests (single run)                             |
| `pnpm test:unit`         | Vitest unit tests (watch mode)                             |
| `pnpm test:e2e`          | Playwright E2E (Chromium, auto-starts dev server on :3000) |
| `pnpm content:sync`      | Import services from XLSX                                  |
| `pnpm content:qa`        | Promptfoo content quality gate                             |
| `pnpm cms:seed:fallback` | Seed Payload CMS from fallback data                        |

Run a single unit test: `pnpm vitest run src/path/to/file.test.ts`

## Architecture

**App Router structure:** Pages under `src/app/` — services, projects, industries, knowledge, testimonials, videos, contacts, about, solutions, licenses, privacy, terms. Root layout (`src/app/layout.tsx`) wraps everything with Navbar, Footer, and GlobalProjectTray.

**Payload CMS (3.x):** Embedded in the Next.js app via `withPayload()` in `next.config.ts`. PostgreSQL backend. Admin UI at `src/app/(payload)/`. Collections defined in `src/collections/`. Toggled via `CMS_ENABLED` env var — when off, falls back to hardcoded content in `src/lib/services-content.ts`.

**API routes** (`src/app/api/`):

- `leads/` — form submissions dispatched to Telegram + SMTP
- `content/` — content API
- `revalidate/` — ISR revalidation
- `events/` — analytics events
- `csp-report/` — CSP violation reports

**Component patterns:**

- UI primitives in `src/components/ui/` follow shadcn-ui conventions (class-variance-authority + tailwind-merge)
- Page sections in `src/components/sections/`, service components in `src/components/services/`
- `AdaptiveProvider` (`src/components/AdaptiveProvider.tsx`) enables performance-adaptive rendering
- Animations use Framer Motion + GSAP

**Content pipeline:** XLSX import → AI draft generation → localization (RU/EN/KZ) → promptfoo validation. Scripts in `scripts/content-gen/` and `scripts/content/`.

## Key Config

- **Path alias:** `@/*` → `./src/*`
- **Fonts:** Inter + Montserrat (Latin + Cyrillic subsets)
- **Colors:** CSS variable-based (`--background`, `--foreground`), primary blue `#2563eb`
- **Remote images:** Unsplash allowed in `next.config.ts`
- **Rate limiting:** Upstash Redis
- **CAPTCHA:** Cloudflare Turnstile
- **Pre-commit:** Husky + lint-staged (ESLint fix + Prettier)

## Testing

- **Unit:** Vitest + jsdom + @testing-library/react. Setup file: `src/test/setup.tsx`. Tests colocated as `*.test.{ts,tsx}`.
- **E2E:** Playwright (Chromium only). Tests in `tests/e2e/`. Retries 2x on CI.

## Environment Variables

See `.env.example` for required vars: Telegram bot, SMTP, Turnstile CAPTCHA, site URL, revalidation secret, `CMS_ENABLED`, PostHog analytics, database URL.
```

### /Users/user/projects/electromax/AGENTS.md
```
# Design System Guidelines for Electromax

## 🎨 Кнопки / Buttons

### Акцентные кнопки (Primary/Accent Buttons)

Все основные акцентные кнопки на сайте должны использовать **21st.dev стиль**:

#### Визуальный стиль:

- **Форма**: Полностью скругленные углы (`rounded-2xl` или `rounded-[16px]`)
- **Фон**: Градиент от `blue-600` к `indigo-600` (`bg-gradient-to-r from-blue-600 to-indigo-600`)
- **Тень**: Многослойная тень с градиентным свечением:
  ```css
  box-shadow:
    0 4px 20px -4px rgba(59, 130, 246, 0.4),
    0 8px 40px -8px rgba(79, 70, 229, 0.3);
  ```
- **Текст**: Белый (`text-white`), жирный (`font-bold` или `font-semibold`), uppercase (`uppercase`), с отслеживанием (`tracking-wider`)
- **Размер**: Отступы `px-8 py-4` для основных CTA

#### Анимации (обязательны):

1. **Hover**:
   - Поднятие вверх (`-translate-y-0.5` или `hover:-translate-y-1`)
   - Усиление тени
   - Легкое свечение сверху (shine effect)
2. **Active**:
   - Уменьшение масштаба (`scale-[0.98]`)
3. **Focus**:
   - Кольцо фокуса с primary цветом

#### Пример кода (React/Tailwind):

```tsx
<motion.button
  whileHover={{
    y: -2,
    boxShadow: "0 8px 30px -4px rgba(59, 130, 246, 0.5), 0 12px 50px -8px rgba(79, 70, 229, 0.35)",
  }}
  whileTap={{ scale: 0.98 }}
  className="relative inline-flex items-center gap-3 px-8 py-4 
    bg-gradient-to-r from-blue-600 to-indigo-600 
    text-white font-bold uppercase tracking-wider text-sm 
    rounded-2xl shadow-[0_4px_20px_-4px_rgba(59,130,246,0.4),0_8px_40px_-8px_rgba(79,70,229,0.3)]
    hover:shadow-[0_8px_30px_-4px_rgba(59,130,246,0.5),0_12px_50px_-8px_rgba(79,70,229,0.35)]
    transition-all duration-300"
>
  Текст кнопки
  <ArrowRight className="w-4 h-4 group-hover:translate-x-1 transition-transform" />
  {/* Shine effect overlay */}
  <div className="absolute inset-0 rounded-2xl bg-gradient-to-b from-white/20 to-transparent opacity-0 hover:opacity-100 transition-opacity duration-300" />
</motion.button>
```

#### Варианты использования:

- **Основной CTA** (Заказать аудит, Получить расчёт, Оставить заявку)
- **Кнопки в карточках услуг**
- **Кнопки в модальных окнах** для подтверждения действия

### Вторичные кнопки (Secondary Buttons)

- **Фон**: Полупрозрачный (`bg-white/10`) или светлый (`bg-surface-secondary`)
- **Граница**: Тонкая граница (`border border-white/20` или `border-border`)
- **Текст**: В зависимости от контекста (белый на темном, темный на светлом)
- **Hover**: Легкое затемнение/осветление фона

#### Пример:

```tsx
<button className="inline-flex items-center gap-2 rounded-2xl border border-white/20 bg-white/10 px-6 py-3 text-white/80 hover:bg-white/15 transition-colors">
  Вторичное действие
</button>
```

### Цветовая палитра

- **Primary**: `#2f5bff` (blue-600)
- **Primary Gradient Start**: `#2563eb` (blue-600)
- **Primary Gradient End**: `#4f46e5` (indigo-600)
- **Background**: `#f7f9fd`
- **Surface**: `#ffffff`, `#f8fafe`
- **Text Primary**: `#10172a`
- **Text Secondary**: `#556276`

### Типографика

- **Заголовки**: Inter Variable, font-weight: 700-800
- **Body**: Inter Variable, font-weight: 400
- **Кнопки**: Uppercase, tracking-wider, font-weight: 600-700

### Анимации

Все интерактивные элементы должны иметь:

- **Duration**: 200-300ms
- **Easing**: `cubic-bezier(0.4, 0, 0.2, 1)` или `[0.22, 1, 0.36, 1]`
- **Hover transitions**: Transform + Shadow
- **Reduced motion support**: `@media (prefers-reduced-motion: reduce)`

### Компоненты UI

#### Button (src/components/ui/button.tsx)

Основной компонент кнопки использует `cva` (class-variance-authority) для вариантов:

- `variant: "default"` - Акцентная кнопка (21st.dev стиль)
- `variant: "outline"` - Кнопка с границей
- `variant: "ghost"` - Прозрачная кнопка
- `variant: "secondary"` - Вторичная кнопка

#### RainbowButton (src/components/ui/RainbowButton.tsx)

Альтернативный компонент для специальных случаев.

### Где применять стиль 21st.dev

1. **Hero секции** - CTA кнопки
2. **AuditSection** - "Заказать аудит"
3. **Service cards** - Кнопки "Подробнее", "Заказать"
4. **Modals** - Первичные действия
5. **Footer** - Основные призывы к действию
6. **Contact forms** - Кнопка отправки

### НЕ применять стиль 21st.dev

- Кнопки-иконки (icon only)
- Маленькие кнопки (sm)
- Текстовые ссылки (link variant)
- Кнопки в таблицах (если их много)

---

## 📱 Responsive

- **Mobile**: Минимальная высота 44px (Apple HIG)
- **Touch targets**: min-width/min-height: 44px
- **Spacing**: Увеличенные отступы на мобильных

## ♿ Accessibility

- **Focus visible**: Обязательное кольцо фокуса
- **ARIA labels**: Для иконок и неясных действий
- **Color contrast**: Минимум 4.5:1
- **Reduced motion**: Уважать предпочтения пользователя
```

### /Users/user/projects/electromax/QWEN.md
```
# Electromax - Project Context

## Project Overview

Electromax is a **Next.js 16** web application for a Russian security systems integrator company. The site showcases engineering services including fire alarm systems (АПС), access control (СКУД), video surveillance (СОТ), structured cabling (СКС), and electrical installations (ЭОМ).

### Tech Stack

| Category            | Technology                                    |
| ------------------- | --------------------------------------------- |
| **Framework**       | Next.js 16.1.6 (App Router)                   |
| **Language**        | TypeScript 5                                  |
| **UI Library**      | React 19                                      |
| **Styling**         | Tailwind CSS 4                                |
| **Animations**      | Framer Motion 12                              |
| **Components**      | Radix UI, Lucide Icons, Material Icons        |
| **Forms**           | Custom form components with Turnstile CAPTCHA |
| **Testing**         | Vitest (unit), Playwright (E2E)               |
| **Linting**         | ESLint 9 + Prettier                           |
| **Package Manager** | pnpm                                          |
| **Node Version**    | 20 LTS (`.nvmrc`)                             |

### Architecture

```
src/
├── app/              # Next.js App Router pages & API routes
│   ├── api/          # API endpoints (e.g., /api/leads)
│   ├── layout.tsx    # Root layout with fonts & metadata
│   └── page.tsx      # Home page
├── components/       # React components
│   ├── forms/        # Form components
│   ├── sections/     # Page sections (Footer, etc.)
│   ├── ui/           # Reusable UI components (Button, Hero, etc.)
│   └── Analytics.tsx # Analytics tracking component
├── data/             # Static data & configuration
│   └── services.ts   # Service catalog with pricing & content
├── lib/              # Utility functions
│   └── utils.ts      # cn() helper for class merging
├── sections/         # Landing page sections
├── styles/           # Global styles
├── test/             # Test utilities
│   └── setup.tsx     # Vitest setup with mocks
└── types/            # TypeScript type definitions
```

## Building and Running

### Prerequisites

```bash
# Install Node.js 20 LTS
nvm install  # reads .nvmrc
```

### Installation

```bash
pnpm install
```

### Development

```bash
pnpm dev              # Start local dev server at http://127.0.0.1:3000
```

### Production

```bash
pnpm build            # Create production build
pnpm start            # Run production server
```

### Testing

```bash
pnpm test             # Run Vitest unit tests (single run)
pnpm test:unit        # Run Vitest in watch mode
pnpm test:e2e         # Run Playwright E2E tests
```

### Code Quality

```bash
pnpm lint             # Run ESLint
pnpm format           # Format code with Prettier
```

## Development Conventions

### Code Style

- **TypeScript**: Strict mode enabled, `tsconfig.json` configures path aliases (`@/*` → `./src/*`)
- **Prettier**: Double quotes, semicolons, trailing commas, 100 char line width
- **ESLint**: Next.js recommended config + TypeScript + Prettier
- **Git Hooks**: Husky runs `lint-staged` on pre-commit (auto-fixes ESLint + Prettier)

### Component Patterns

- **UI Components**: Located in `src/components/ui/`, use `cn()` utility for conditional classes
- **Class Merging**: Use `cn()` from `@/lib/utils` for Tailwind class composition
- **Icons**: Material Icons Outlined (Google Fonts) + Lucide React icons
- **Styling**: Tailwind CSS with CSS variables for theme colors (`--background`, `--foreground`, `--font-*`)

### Testing Practices

- **Unit Tests**: Vitest with `jsdom` environment, Testing Library for React
- **E2E Tests**: Playwright configured in `tests/e2e/`
- **Test Files**: Named `*.test.ts` or `*.spec.ts` in `src/**`
- **Mocks**: Next.js `Image` component mocked in test setup

### Project Structure Conventions

- **Path Alias**: Use `@/` instead of relative imports (`@/components/ui/button`)
- **Service Data**: All service configurations in `src/data/services.ts` with type `ServiceConfig`
- **API Routes**: Next.js App Router API in `src/app/api/`

## Key Configuration Files

| File                   | Purpose                                      |
| ---------------------- | -------------------------------------------- |
| `next.config.ts`       | Next.js configuration                        |
| `tailwind.config.ts`   | Tailwind theme customization (colors, fonts) |
| `tsconfig.json`        | TypeScript config with path aliases          |
| `vitest.config.ts`     | Vitest test configuration                    |
| `playwright.config.ts` | Playwright E2E configuration                 |
| `eslint.config.mjs`    | ESLint flat config                           |
| `.prettierrc`          | Prettier formatting rules                    |
| `pnpm-workspace.yaml`  | pnpm workspace configuration                 |

## Documentation

Internal documentation is stored in `docs/`:

- **Service Specs**: `APS.md`, `SKUD.md`, `SOT.md`, `EOM.md`, etc.
- **Marketing**: Source research and strategy documents
- **Reports**: Technical reports and implementation guides

## Notes

- Site content is in **Russian** (lang attribute set to `ru`)
- Uses Cloudflare Turnstile for form protection (`@marsidev/react-turnstile`)
- Email functionality via `nodemailer` for lead submissions
- Framer Motion used for page transitions and animations
```

### /Users/user/projects/electromax/.qwen/PROJECT_SUMMARY.md
```
The user wants me to create a comprehensive project summary in markdown format based on the conversation history. Let me analyze what has been accomplished:

1. **Project Overview**: Electromax is a Next.js 16 website for a Russian security systems integrator company
2. **Tech Stack**: Next.js 16.1.6, React 19, TypeScript, Tailwind CSS 4, Vitest, Playwright, pnpm
3. **Main Work Done**: UI/UX improvements across multiple weeks (P0, P1, P2 priorities)

Let me organize the key accomplishments:

- Created new components (ProblemSection, ProcessTimeline, EquipmentList, QuizModal, TelegramWidget, Skeleton)
- Created new pages (about, projects, contacts, licenses, 404)
- Updated existing pages with improvements
- Added SEO (sitemap, robots)
- Fixed various build errors

Current status: Build was running but cancelled. Need to note what's complete and what's pending.# Electromax UI/UX Improvement Project

## Overall Goal

Comprehensive UI/UX enhancement of the Electromax Next.js website for a Russian security systems integrator, implementing industry-standard design patterns, improving conversion flows, and populating all pages with professional content.

## Key Knowledge

### Technology Stack

- **Framework**: Next.js 16.1.6 (App Router, Turbopack)
- **Language**: TypeScript 5 (strict mode)
- **UI**: React 19, Tailwind CSS 4, Framer Motion 12
- **Icons**: Material Icons Outlined + Lucide React
- **Testing**: Vitest (unit), Playwright (E2E)
- **Package Manager**: pnpm
- **Node Version**: 20 LTS

### Architecture

```
src/
├── app/              # Next.js App Router pages
├── components/       # React components (forms, sections, ui)
├── data/             # Static data (services.ts, projects.ts)
├── lib/              # Utilities (phone.ts, leads.ts, utils.ts)
├── sections/         # Landing page sections
├── styles/           # Global CSS
└── types/            # TypeScript definitions
```

### Build & Development Commands

```bash
pnpm install          # Install dependencies
pnpm dev              # Local dev server (http://127.0.0.1:3000)
pnpm build            # Production build
pnpm start            # Production server
pnpm lint             # ESLint
pnpm format           # Prettier
pnpm test             # Vitest unit tests
pnpm test:e2e         # Playwright E2E tests
```

### Design System Conventions

- **Path Alias**: `@/*` → `./src/*`
- **Class Merging**: `cn()` from `@/lib/utils`
- **Phone Validation**: `formatPhone()`, `isValidRuPhone()` from `@/lib/phone`
- **Styling**: Tailwind with CSS variables (`--background`, `--foreground`, `--font-*`)
- **Components**: shadcn/ui style patterns

## Recent Actions

### Week 1 (P0 — Critical) ✅ COMPLETED

| Task                              | Status | Files Created/Modified                                   |
| --------------------------------- | ------ | -------------------------------------------------------- |
| Problem section for service pages | ✅     | `src/components/sections/ProblemSection.tsx`             |
| Process timeline component        | ✅     | `src/components/sections/ProcessTimeline.tsx`            |
| Equipment list component          | ✅     | `src/components/sections/EquipmentList.tsx`              |
| About page                        | ✅     | `src/app/about/page.tsx`                                 |
| Contacts page                     | ✅     | `src/app/contacts/page.tsx`, `layout.tsx`, `metadata.ts` |
| Custom 404 page                   | ✅     | `src/app/not-found.tsx`                                  |
| Footer with all 8 services        | ✅     | Already implemented                                      |

### Week 2 (P1 — Important) ✅ COMPLETED

| Task                          | Status | Files Created/Modified                                                           |
| ----------------------------- | ------ | -------------------------------------------------------------------------------- |
| Phone mask validation         | ✅     | `src/lib/phone.ts`                                                               |
| Problems section on homepage  | ✅     | `src/app/page.tsx`                                                               |
| Social proof in Hero          | ✅     | `src/components/ui/hero.tsx`                                                     |
| Projects page with 6 projects | ✅     | `src/app/projects/page.tsx`, `layout.tsx`, `metadata.ts`, `src/data/projects.ts` |
| Licenses page                 | ✅     | `src/app/licenses/page.tsx`                                                      |
| CTA + micro-copy improvements | ✅     | Multiple files                                                                   |
| Phone in header               | ✅     | `src/app/page.tsx`                                                               |

### Week 3 (P2 — Experience) ✅ COMPLETED

| Task                          | Status | Files Created/Modified                                   |
| ----------------------------- | ------ | -------------------------------------------------------- |
| Quiz calculator modal         | ✅     | `src/components/ui/QuizModal.tsx`                        |
| Telegram widget               | ✅     | `src/components/ui/TelegramWidget.tsx`                   |
| Skeleton loading components   | ✅     | `src/components/ui/Skeleton.tsx`                         |
| Service page Suspense loading | ✅     | `src/app/services/[slug]/ServiceContent.tsx`, `page.tsx` |
| Floating quiz button          | ✅     | `src/app/page.tsx`                                       |

### Week 4 (P3 — SEO/A11y) ✅ COMPLETED

| Task                   | Status | Files Created/Modified                        |
| ---------------------- | ------ | --------------------------------------------- |
| Sitemap.xml            | ✅     | `src/app/sitemap.ts`                          |
| Robots.txt             | ✅     | `src/app/robots.ts`                           |
| Metadata for all pages | ✅     | Separate `metadata.ts` + `layout.tsx` pattern |

### Content Created

- **6 Projects** with full details (budget, timeline, systems, features)
- **8 Services** fully populated (problems, process, equipment)
- **3 Licenses** (MЧС, СРО design, СРО construction)
- **2 ISO Certificates** (9001, 14001)
- **3 Awards/Diplomas**
- **Company timeline** (2014-2025)
- **4 Company values**

## Current Plan

### Completed [DONE]

1. [DONE] All P0 critical tasks (service page content, new pages, 404)
2. [DONE] All P1 important tasks (forms, social proof, projects, licenses)
3. [DONE] All P2 experience tasks (quiz, Telegram, skeletons)
4. [DONE] All P3 SEO tasks (sitemap, robots, metadata)
5. [DONE] Phone mask validation across all forms
6. [DONE] Telegram widget in layout
7. [DONE] Quiz modal with 4-step flow

### Pending [TODO]

1. [TODO] Verify production build completes successfully (build was cancelled)
2. [TODO] Unit tests for new components (Skeleton, QuizModal, TelegramWidget)
3. [TODO] E2E tests for new pages (/about, /projects, /licenses)
4. [TODO] Image optimization with Next.js Image component + placeholders
5. [TODO] Accessibility audit (WCAG 2.2 AA compliance)
6. [TODO] Performance optimization (Core Web Vitals)

### Known Issues to Resolve

1. Build errors related to `Info` icon from lucide-react (replaced with Material Icons)
2. Client/Server component separation for pages with metadata (resolved with layout.tsx pattern)
3. Phone validation utility must not use React hooks (resolved)

### Next Recommended Steps

1. Run `pnpm build` to verify compilation
2. Run `pnpm test` to check existing tests pass
3. Add unit tests for new UI components
4. Implement image optimization for project photos
5. Add accessibility testing with axe-core

## Project Metrics (Expected)

| Metric            | Target |
| ----------------- | ------ |
| Conversion rate   | +35%   |
| Time on site      | +25%   |
| Bounce rate       | -20%   |
| Pages per session | 3+     |
| Lighthouse score  | 90+    |

## Documentation Files Created

- `docs/full_improvement_plan.md` — Complete audit and roadmap
- `docs/implementation_report.md` — Progress report Weeks 1-2
- `docs/ui_ux_improvement_plan.md` — Initial UX recommendations
- `QWEN.md` — Project context for AI assistant

---

## Summary Metadata

**Update time**: 2026-02-24T05:59:27.412Z
```

