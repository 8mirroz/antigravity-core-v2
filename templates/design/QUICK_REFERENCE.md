# Quick Reference Card

> Print or pin this page for fast access during development.

---

## 🎨 Design Tokens

### Glass Classes

| Class | Effect |
|-------|--------|
| `.ag-glass` | Standard (72%, 16px blur) |
| `.ag-glass-subtle` | Light (50%, 12px) |
| `.ag-glass-strong` | Heavy (85%, 24px) |
| `.ag-liquid` | Refraction + inner shadow |

### Gradients

| Class | Usage |
|-------|-------|
| `.ag-gradient-aurora` | 5-color animated |
| `.ag-gradient-mesh` | 4-point radial |
| `.ag-text-gradient-aurora` | Gradient text |

### Animations

| Class | Effect |
|-------|--------|
| `.ag-border-animated` | Rotating gradient border |
| `.ag-shimmer` | Loading shimmer |
| `.ag-hover-lift` | 4px lift on hover |
| `.ag-holographic` | Holographic shimmer |

### Hover Effects

| Class | Behavior |
|-------|----------|
| `.ag-hover-lift` | `translateY(-4px)` + shadow |
| `.ag-hover-scale` | `scale(1.02)` |
| `.ag-hover-glow` | Glow shadow |

---

## 🧩 Component Variants

### Button
```
variant: default | secondary | accent | outline | ghost | link | glass | gradient | danger | success
size: sm | md | lg | xl | icon
```

### Card
```
variant: default | glass | liquid | elevated | outline | holographic | gradient | mesh | animated
padding: none | sm | md | lg | xl
hover: lift | scale | glow | none
```

### Badge
```
variant: default | secondary | outline | success | warning | danger | info | glass | gradient
features: dot, pulse
```

### Input
```
variant: default | glass | filled | flush | error
size: sm | md | lg
withIcon: left | right | none
```

---

## 🔧 Hooks

```tsx
useMediaQuery("(max-width: 768px)")
useIsMobile()
useIsTablet()
useIsDesktop()
useTheme()           // { theme, setTheme, toggleTheme }
useLocalStorage(key, initial)  // [value, setValue, remove]
useCopyToClipboard() // [copied, copy]
useDebounce(value, 300)
useIntersectionObserver()
usePrefersReducedMotion()
useMousePosition(ref)
useScrollPosition()
```

---

## 🐍 Token Generator

```bash
# List styles
python3 templates/design/scripts/token_generator.py list

# Generate CSS
python3 templates/design/scripts/token_generator.py generate \
  --style glassmorphism --output tokens.css

# Generate Tailwind
python3 templates/design/scripts/token_generator.py generate \
  --style minimalism --format tailwind --output theme.ts

# Generate Types
python3 templates/design/scripts/token_generator.py generate \
  --format types --output token-types.ts
```

**Styles:** `default`, `glassmorphism`, `minimalism`, `liquid`, `aurora`
**Formats:** `css`, `tailwind`, `types`, `json`

---

## 🔮 Vault Commands

```bash
# Setup vault
bash templates/obsidian-vault/scripts/setup_vault.sh

# Sync docs → vault
bash scripts/sync_vault.sh

# Watch mode
bash scripts/sync_vault.sh --watch

# Health check
python3 templates/obsidian-vault/scripts/obsidian_health.py --check-mcp

# Bootstrap project
bash scripts/bootstrap_project.sh --name my-app --bundle full
```

---

## 📊 Quick Stats

| Metric | Count |
|--------|-------|
| CSS Tokens | 80+ |
| Utility Classes | 30+ |
| Component Variants | 50+ |
| Animation Keyframes | 13 |
| React Hooks | 12 |
| Templater Templates | 4 |
| Dataview Queries | 15+ |
| Vault Patterns | 4 |

---

## 🔗 File Locations

| Resource | Path |
|----------|------|
| Design tokens | `templates/design/base-theme.css` |
| Utilities | `templates/design/utilities.css` |
| Components | `templates/design/components.ts` |
| Hooks | `templates/design/hooks.ts` |
| Tailwind preset | `templates/design/tailwind.theme.preset.ts` |
| Token CLI | `templates/design/scripts/token_generator.py` |
| Vault template | `templates/obsidian-vault/` |
| Setup script | `templates/obsidian-vault/scripts/setup_vault.sh` |
| Health check | `templates/obsidian-vault/scripts/obsidian_health.py` |
| Bootstrap | `scripts/bootstrap_project.sh` |
| Sync script | `scripts/sync_vault.sh` |
