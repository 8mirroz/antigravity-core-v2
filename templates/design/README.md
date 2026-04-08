# Antigravity Design System v3.0

**Premium dark-first design system** with glassmorphism, aurora gradients, liquid glass, and micro-interactions.
Built on CSS custom properties, Tailwind CSS, and Radix UI primitives.

**Inspired by:** shadcn/ui, Linear, Vercel, Resend, Magic UI, Radix Themes

---

## 📦 What's Inside

```
templates/design/
├── base-theme.css           # Design tokens v3.0 (CSS custom properties)
├── utilities.css            # Advanced utilities (glass, gradients, animations)
├── tailwind.theme.preset.ts # Tailwind CSS preset (maps tokens → utilities)
├── components.ts            # React component templates (CVA + forwardRef)
├── hooks.ts                 # React hooks library (10+ hooks)
├── scripts/
│   └── token_generator.py   # Python token generator (BM25 integration)
└── README.md                # This file
```

---

## 🚀 Quick Start

### 1. Import CSS

```tsx
// In your app root (app/layout.tsx or main.tsx)
import "../../templates/design/base-theme.css";
import "../../templates/design/utilities.css";
```

### 2. Configure Tailwind

```ts
// tailwind.config.ts
import { antigravityThemePreset } from "../../templates/design/tailwind.theme.preset";

export default {
  presets: [antigravityThemePreset],
  content: ["./src/**/*.{ts,tsx}"],
  // ... rest of your config
};
```

### 3. Use Components

```tsx
import { Button, Card, Badge } from "../../templates/design/components";

function App() {
  return (
    <Card variant="glass" padding="lg" hover="lift">
      <h2 className="text-2xl font-semibold ag-text-gradient-aurora">
        Hello Aurora
      </h2>
      <Button variant="gradient" size="lg">
        Get Started
      </Button>
      <Badge variant="success" dot pulse>
        Active
      </Badge>
    </Card>
  );
}
```

### 4. Use Hooks

```tsx
import { useTheme, useMediaQuery, useCopyToClipboard } from "../../templates/design/hooks";

function ThemeToggle() {
  const { theme, toggleTheme } = useTheme();
  const isMobile = useMediaQuery("(max-width: 768px)");
  const [copied, copy] = useCopyToClipboard();

  return (
    <button onClick={toggleTheme}>
      {copied ? "Copied!" : `Theme: ${theme}`}
    </button>
  );
}
```

---

## 🎨 Design Tokens

### Color Palette

| Token | Dark | Light | Usage |
|-------|------|-------|-------|
| `--ag-color-primary` | `#6366f1` | `#6366f1` | Primary actions |
| `--ag-color-secondary` | `#8b5cf6` | `#8b5cf6` | Secondary actions |
| `--ag-color-accent` | `#f97316` | `#f97316` | Highlights, CTAs |
| `--ag-bg-base` | `#09090b` | `#ffffff` | Page background |
| `--ag-bg-surface` | `#18181b` | `#f4f4f5` | Card backgrounds |

### Glass Variants

| Class | Effect |
|-------|--------|
| `.ag-glass` | Standard glass (72% opacity, 16px blur) |
| `.ag-glass-subtle` | Subtle glass (50% opacity, 12px blur) |
| `.ag-glass-strong` | Strong glass (85% opacity, 24px blur) |
| `.ag-liquid` | Liquid glass (refraction + inner shadow) |

### Gradients

| Class | Description |
|-------|-------------|
| `.ag-gradient-aurora` | 5-color aurora gradient |
| `.ag-gradient-mesh` | 4-point radial mesh |
| `.ag-gradient-primary` | Indigo → Violet |
| `.ag-text-gradient-aurora` | Aurora gradient text |

### Animations

| Class | Effect |
|-------|--------|
| `.ag-border-animated` | Rotating gradient border |
| `.ag-shimmer` | Shimmer loading effect |
| `.ag-hover-lift` | Lift on hover (4px + shadow) |
| `.ag-holographic` | Holographic card shimmer |
| `.ag-pulse-ring` | Pulse ring animation |

### Micro-interactions

| Class | Behavior |
|-------|----------|
| `.ag-transition` | Smooth default transition |
| `.ag-transition-spring` | Spring-based motion |
| `.ag-hover-scale` | Scale 1.02 on hover |
| `.ag-hover-glow` | Glow shadow on hover |
| `.ag-focus-ring` | Accessible focus indicator |

---

## 🧩 Components

All components use **CVA (class-variance-authority)** + **forwardRef** + **asChild** pattern.

### Button

```tsx
<Button variant="glass" size="lg" loading>
  Submit
</Button>

// Variants: default | secondary | accent | outline | ghost | link | glass | gradient | danger | success
// Sizes: sm | md | lg | xl | icon
```

### Card

```tsx
<Card variant="holographic" padding="xl" hover="lift" interactive>
  <CardHeader>
    <CardTitle>Premium Card</CardTitle>
    <CardDescription>With holographic shimmer</CardDescription>
  </CardHeader>
  <CardContent>Content here</CardContent>
  <CardFooter>
    <Button>Action</Button>
  </CardFooter>
</Card>

// Variants: default | glass | liquid | elevated | outline | holographic | gradient | mesh | animated
```

### Badge

```tsx
<Badge variant="success" dot pulse>
  Online
</Badge>

// Variants: default | secondary | outline | success | warning | danger | info | glass | gradient
```

### Input

```tsx
<Input variant="glass" size="lg" withIcon="left" />

// Variants: default | glass | filled | flush | error
```

### Avatar

```tsx
<Avatar 
  size="xl" 
  ring="primary" 
  status="online" 
  src="/avatar.jpg" 
  alt="User" 
/>
```

---

## 🔧 Hooks

| Hook | Purpose |
|------|---------|
| `useMediaQuery(query)` | Match CSS media queries |
| `useIsMobile(breakpoint?)` | Mobile detection |
| `useIntersectionObserver(opts)` | Visibility detection |
| `useLocalStorage(key, initial)` | Persistent state |
| `useTheme()` | Theme management (dark/light/system) |
| `useCopyToClipboard(delay?)` | Copy feedback |
| `useKeyboardShortcut(key, cb, opts)` | Global hotkeys |
| `useDebounce(value, delay)` | Debounce values |
| `useMousePosition(ref?)` | Cursor tracking |
| `useScrollPosition()` | Scroll Y position |
| `useResizeObserver()` | Element resize detection |
| `usePrefersReducedMotion()` | Accessibility |

---

## 🌗 Themes

Three built-in themes controlled by `data-theme` attribute:

```html
<!-- Dark (default) -->
<html data-theme="dark">

<!-- Light -->
<html data-theme="light">

<!-- High Contrast (Accessibility) -->
<html data-theme="high-contrast">
```

### Using the Theme Hook

```tsx
import { useTheme } from "../../templates/design/hooks";

function Settings() {
  const { theme, setTheme, toggleTheme } = useTheme();
  
  return (
    <select value={theme} onChange={e => setTheme(e.target.value)}>
      <option value="dark">Dark</option>
      <option value="light">Light</option>
      <option value="high-contrast">High Contrast</option>
    </select>
  );
}
```

---

## 🐍 Token Generator

Generate custom design tokens from the BM25 design system:

```bash
# List available styles
python3 templates/design/scripts/token_generator.py list

# Generate CSS tokens
python3 templates/design/scripts/token_generator.py generate \
  --style glassmorphism \
  --output custom-tokens.css

# Generate Tailwind preset
python3 templates/design/scripts/token_generator.py generate \
  --style minimalism \
  --format tailwind \
  --output custom-theme.ts

# Generate TypeScript types
python3 templates/design/scripts/token_generator.py generate \
  --format types \
  --output token-types.ts
```

### Supported Styles

| Style | Description |
|-------|-------------|
| `default` | Antigravity standard (dark glass) |
| `glassmorphism` | Frosted glass emphasis |
| `minimalism` | Clean, no glass, subtle borders |
| `liquid` | Liquid glass with refraction |
| `aurora` | Aurora gradients everywhere |

---

## 📐 Architecture

```
┌─────────────────────────────────────────────────────┐
│                 base-theme.css                       │
│  CSS Custom Properties (60+ tokens)                  │
│  Colors, spacing, radii, shadows, motion, z-index   │
└──────────────────────┬──────────────────────────────┘
                       │
          ┌────────────┼────────────┐
          ▼            ▼            ▼
┌─────────────┐ ┌──────────┐ ┌──────────────┐
│utilities.css│ │Tailwind  │ │ Components.ts│
│ Glass,      │ │ Preset   │ │ CVA +        │
│ gradients,  │ │ Maps     │ │ forwardRef   │
│ animations  │ │ tokens → │ │ + asChild    │
│             │ │ utilities│ │              │
└─────────────┘ └──────────┘ └──────────────┘
                       │
                       ▼
              ┌────────────────┐
              │   hooks.ts     │
              │ 12 React hooks │
              │ Theme, media,  │
              │ clipboard, etc │
              └────────────────┘
```

---

## 🎯 Best Practices

### Performance
- Use `.ag-glass-subtle` for lists/tables (lighter backdrop blur)
- Avoid `.ag-gradient-mesh` on scrollable containers
- Prefer CSS animations over framer-motion for simple transitions
- Use `useDebounce` with search inputs (300ms default)

### Accessibility
- All interactive elements get `.ag-focus-ring` automatically via components
- Use `usePrefersReducedMotion()` to disable animations
- High contrast theme available via `data-theme="high-contrast"`
- Screen-reader utilities: `.ag-sr-only`, `.ag-visually-hidden`

### Responsive Design
```tsx
const isMobile = useIsMobile();
const isTablet = useIsTablet();
const isDesktop = useIsDesktop();

// Or use CSS containers
<div className="ag-container">
  <h1>Centered content</h1>
</div>
```

---

## 🔗 Related

- **Design System Engine:** `repos/packages/design-system/` (BM25 search over CSV data)
- **UI Components (Memfree):** `repos/memfree/frontend/components/ui/` (48 shadcn components)
- **Skills:** `.agent/skills/design-system-architect/`, `.agent/skills/ui-premium/`
- **UI Libraries Registry:** `docs/ki/UI_LIBRARIES_REGISTRY_RU.md`

---

## 📝 License

Part of Antigravity Core — Agent OS Platform.
