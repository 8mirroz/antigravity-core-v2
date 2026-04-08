---
created: "<% tp.date.now("YYYY-MM-DD HH:mm") %>"
type: design-system
version: "3.0"
style: "<% tp.system.prompt("Style: glassmorphism | minimalism | liquid | aurora") %>"
project: "<% tp.system.prompt("Project name") %>"
tags: [design, tokens, "<% tp.date.now("YYYY-MM") %>"]
source: agent-generation
complexity: C3
---

# Design System: <% tp.system.prompt("Project name") %>

> [!info] Metadata
> **Generated:** <% tp.date.now("YYYY-MM-DD HH:mm") %>
> **Style:** <% tp.system.prompt("Style") %>
> **Version:** 3.0
> **Source:** Antigravity Design System Engine

## MASTER Tokens

### Color Palette
- Primary: `--ag-color-primary: #6366f1`
- Secondary: `--ag-color-secondary: #8b5cf6`
- Accent: `--ag-color-accent: #f97316`
- Success: `--ag-color-success: #22c55e`
- Warning: `--ag-color-warning: #eab308`
- Danger: `--ag-color-danger: #ef4444`

### Glass Configuration
- BG Opacity: `0.72`
- Border Opacity: `0.08`
- Blur: `16px`
- Highlight: `0.04`

### Typography
- Sans: `Inter, Outfit, system-ui, sans-serif`
- Mono: `JetBrains Mono, Fira Code, monospace`
- Display: `Outfit, Inter, system-ui, sans-serif`

### Shadows
- XS: `0 1px 2px rgba(0,0,0,0.3)`
- SM: `0 1px 2px rgba(0,0,0,0.4)`
- MD: `0 4px 12px rgba(0,0,0,0.5)`
- LG: `0 8px 32px rgba(0,0,0,0.6)`
- Glow: `0 0 24px rgba(99,102,241,0.35)`

## Design Decisions

### Rationale
<!-- Why this style was chosen -->

### Trade-offs
<!-- What was sacrificed for this design -->

### Alternatives Considered
<!-- Other styles that were evaluated -->

## Component Variants

| Component | Variants | Notes |
|-----------|----------|-------|
| Button | 10 variants | glass, gradient, loading |
| Card | 9 variants | holographic, liquid, mesh |
| Badge | 9 variants | dot, pulse indicators |
| Input | 5 variants | glass, filled, flush |

## Page Overrides

<!-- Link to page-specific overrides -->
- [[main]] — Main page overrides

## Related

- [[ADR-002]] — BM25 over HNSW decision
- [[UI_LIBRARIES_REGISTRY]] — External library preferences
- [[design-review]] — Review notes

## Generation Log

```bash
python3 templates/design/scripts/token_generator.py generate \
  --style <% tp.system.prompt("Style") %> \
  --format css \
  --output custom-tokens.css
```
