---
created: 2026-04-08
type: design-system
version: "3.0"
style: glassmorphism
project: antigravity-core
tags: [design, tokens, master]
source: agent-generation
complexity: C3
---

# Design System: Antigravity Core MASTER

> [!info] MASTER Design System
> **Version:** 3.0
> **Style:** Glassmorphism + Aurora
> **Generated:** 2026-04-08
> **Source:** Antigravity Design System Engine
> **Theme:** Dark-first, 3 themes (dark, light, high-contrast)

## Token Registry

### Colors

| Token | Value | Usage |
|-------|-------|-------|
| `--ag-color-primary` | `#6366f1` | Primary actions, links |
| `--ag-color-secondary` | `#8b5cf6` | Secondary actions |
| `--ag-color-accent` | `#f97316` | Highlights, CTAs |
| `--ag-color-success` | `#22c55e` | Success states |
| `--ag-color-warning` | `#eab308` | Warning states |
| `--ag-color-danger` | `#ef4444` | Error states |
| `--ag-color-info` | `#0ea5e9` | Info states |

### Aurora Palette

| Token | Value |
|-------|-------|
| `--ag-aurora-1` | `#6366f1` (indigo) |
| `--ag-aurora-2` | `#8b5cf6` (violet) |
| `--ag-aurora-3` | `#ec4899` (pink) |
| `--ag-aurora-4` | `#06b6d4` (cyan) |
| `--ag-aurora-5` | `#10b981` (emerald) |

### Surfaces

| Token | Dark | Light |
|-------|------|-------|
| `--ag-bg-base` | `#09090b` | `#ffffff` |
| `--ag-bg-surface` | `#18181b` | `#f4f4f5` |
| `--ag-bg-elevated` | `#27272a` | `#e4e4e7` |
| `--ag-bg-overlay` | `#3f3f46` | `#d4d4d8` |

### Glass

| Token | Value |
|-------|-------|
| `--ag-glass-bg` | `rgba(24, 24, 27, 0.72)` |
| `--ag-glass-border` | `rgba(255, 255, 255, 0.08)` |
| `--ag-glass-blur` | `16px` |
| `--ag-glass-highlight` | `rgba(255, 255, 255, 0.04)` |

### Typography

| Token | Value |
|-------|-------|
| `--ag-font-sans` | `Inter, Outfit, system-ui, sans-serif` |
| `--ag-font-mono` | `JetBrains Mono, Fira Code, monospace` |
| `--ag-font-display` | `Outfit, Inter, system-ui, sans-serif` |

### Motion

| Token | Value | Usage |
|-------|-------|-------|
| `--ag-duration-fast` | `100ms` | Micro-interactions |
| `--ag-duration-base` | `200ms` | Default transitions |
| `--ag-duration-slow` | `400ms` | Modal open/close |
| `--ag-ease-out` | `cubic-bezier(0.16, 1, 0.3, 1)` | Exit animations |
| `--ag-ease-spring` | `cubic-bezier(0.34, 1.56, 0.64, 1)` | Hover effects |

## Component Variants

### Button (10 variants × 5 sizes)
- **Variants:** default, secondary, accent, outline, ghost, link, glass, gradient, danger, success
- **Sizes:** sm, md, lg, xl, icon
- **Features:** loading state, asChild support, focus ring

### Card (9 variants)
- **Variants:** default, glass, liquid, elevated, outline, holographic, gradient, mesh, animated
- **Compound:** CardHeader, CardTitle, CardDescription, CardContent, CardFooter
- **Hover Effects:** lift, scale, glow

### Badge (9 variants)
- **Variants:** default, secondary, outline, success, warning, danger, info, glass, gradient
- **Features:** dot indicator, pulse animation

### Input (5 variants)
- **Variants:** default, glass, filled, flush, error
- **Sizes:** sm, md, lg

### Avatar (6 sizes × 5 rings × 4 statuses)
- **Sizes:** xs, sm, md, lg, xl, 2xl
- **Rings:** none, primary, success, warning, danger
- **Status:** none, online, offline, busy

## Animation Keyframes (13 total)

| Name | Duration | Usage |
|------|----------|-------|
| `aurora-shift` | 8s infinite | Aurora backgrounds |
| `mesh-float` | 15s infinite | Mesh backgrounds |
| `pulse-ring` | 2s infinite | Status indicators |
| `shimmer` | 2s infinite | Loading states |
| `skeleton` | 1.5s infinite | Skeleton placeholders) |
| `border-spin` | 4s infinite | Animated borders |
| `fade-up` | 0.5s | Content reveal |
| `fade-down` | 0.5s | Dropdown open |
| `fade-in` | 0.4s | Overlay appear |
| `zoom-in` | 0.2s | Modal open |
| `accordion-down` | 0.2s | Accordion expand |
| `slide-in-left` | 0.3s | Drawer open (left) |
| `slide-in-right` | 0.3s | Drawer open (right) |

## External Libraries

```dataview
TABLE version, status, purpose
FROM "knowledge/design"
WHERE type = "library-reference"
SORT status ASC
```

| Library | Version | Purpose |
|---------|---------|---------|
| shadcn/ui | latest | Core component system |
| Radix UI | latest | Headless primitives |
| Magic UI | latest | Animated components |
| class-variance-authority | latest | Variant composition |
| tailwind-merge + clsx | latest | className merging |
| framer-motion | latest | Complex animations |
| lucide-react | latest | Icon system |

## Page Overrides

- [[main]] — Main page overrides (spacing adjustments for hero)

## Related

- [[UI_LIBRARIES_REGISTRY]] — External library preferences
- [[ADR-002]] — BM25 over HNSW decision
- [[evolution]] — Design system evolution canvas

## Generation Command

```bash
python3 templates/design/scripts/token_generator.py generate \
  --style glassmorphism \
  --format css \
  --output knowledge/design/tokens/glassmorphism.md
```
