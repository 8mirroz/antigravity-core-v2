---
created: 2026-04-08
type: adr
status: accepted
task_id: DESIGN-SYSTEM-V3
complexity: C3
decision_by: agent
reviewed_by: pending
tags: [adr, design, decision]
supersedes: design-system-v2
superseded_by:
---

# ADR: Upgrade Design System to v3.0 with Aurora + Liquid Glass

> [!info] Metadata
> **Date:** 2026-04-08
> **Status:** Accepted
> **Task:** DESIGN-SYSTEM-V3

## Context

Design system v2.0 had basic glassmorphism and color tokens. The codebase evolved significantly:
- Memfree frontend introduced 48 shadcn components with premium animations
- Design system engine (Python) gained 10 domains × 13 stacks of UI knowledge
- Obsidian integration added knowledge vault with semantic search
- Multiple premium patterns emerged: aurora gradients, liquid glass, holographic cards

## Decision

Upgrade design system to v3.0 with:
1. **Aurora gradients** — 5-color animated gradient system
2. **Liquid glass** — Refraction + inner shadow variant
3. **Micro-interactions** — 6 hover/transition presets
4. **Mesh backgrounds** — 4-point radial gradients
5. **Animated borders** — Rotating gradient borders
6. **Noise textures** — SVG-based subtle grain
7. **3 themes** — Dark, light, high-contrast with full coverage
8. **13 animation keyframes** — Complete motion system
9. **Token generator CLI** — Python → CSS/TS/JSON export
10. **Component library** — CVA + forwardRef + asChild pattern
11. **Hooks library** — 12 React hooks for responsive/accessible UX

## Alternatives Considered

| Alternative | Pros | Cons | Why Rejected |
|-------------|------|------|--------------|
| Keep v2.0 + patch | Minimal effort | Doesn't capture evolved patterns | Patterns would be lost |
| Full redesign | Complete control | Loses v2.0 compatibility | Breaking change for existing projects |
| Adopt external system | Less maintenance | Loses custom tokens | Aurora/liquid glass unique to us |

## Consequences

### Positive
- All premium patterns from codebase are now codified
- Obsidian vault integration enables design system evolution tracking
- Token generator enables custom style generation
- Component library matches production quality of memfree
- 3 themes meet accessibility requirements

### Negative
- CSS file size grew 4x (150 → 591 lines)
- More tokens to maintain (40 → 80+)
- Component templates require CVA dependency
- Learning curve for new utilities (30+ classes)

### Risks
- Token naming consistency at scale → Mitigated with `.ag-` prefix convention
- Animation performance on low-end devices → Mitigated with `prefers-reduced-motion`
- Theme coverage gaps → Mitigated with high-contrast theme testing

## Compliance

- [x] Tokens defined in `base-theme.css`
- [x] Utilities defined in `utilities.css`
- [x] Tailwind preset updated
- [x] Component templates created
- [x] Hook library created
- [x] Token generator CLI created
- [x] Documentation updated (README.md)
- [x] Vault template created with MASTER.md
- [ ] Vault synced with `sync_vault.sh`

## Related

- [[P-GLASS-CARD]] — Glass card pattern using v3.0 tokens
- [[P-AURORA-GRADIENT]] — Aurora gradient pattern
- [[P-CVA-COMPONENT]] — Component architecture pattern
- [[MASTER]] — Current design system master document

## Notes

This decision was driven by the natural evolution of the codebase. The best patterns from memfree, design system engine, and sandbox projects were extracted and codified into a unified system.
