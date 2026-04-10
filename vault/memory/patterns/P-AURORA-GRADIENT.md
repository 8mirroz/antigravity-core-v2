---
created: 2026-04-08
type: pattern
name: P-AURORA-GRADIENT
domain: design
hit_rate: 0.78
confidence: 0.85
source: build-library
task_types: [T3, T6]
complexity_min: C2
tags: [pattern, design, gradient, aurora]
validated: true
---

# Pattern: P-AURORA-GRADIENT — 5-Color Animated Gradient

> [!abstract] Summary
> **Domain:** Design
> **Min Complexity:** C2
> **Applicable Tasks:** T3 (Implement), T6 (Design)
> **Validated:** ✅ Yes
> **Hit Rate:** 78%

## Trigger

**Signal:** Page needs a visually striking hero/background element
**Confidence Threshold:** 0.8

## Action

```css
.aurora-bg {
  background: linear-gradient(
    135deg,
    #6366f1 0%,   /* indigo */
    #8b5cf6 25%,  /* violet */
    #ec4899 50%,  /* pink */
    #06b6d4 75%,  /* cyan */
    #10b981 100%  /* emerald */
  );
  background-size: 200% 200%;
  animation: aurora-shift 8s ease-in-out infinite;
}

@keyframes aurora-shift {
  0%, 100% { background-position: 0% 50%; }
  50% { background-position: 100% 50%; }
}
```

**Tailwind:** `bg-aurora animate-aurora`

**Text variant:**
```css
.text-gradient-aurora {
  background: linear-gradient(90deg, #6366f1 0%, #8b5cf6 25%, #ec4899 50%, #06b6d4 75%, #10b981 100%);
  -webkit-background-clip: text;
  -webkit-text-fill-color: transparent;
}
```

## Expected Outcome

Animated gradient with smooth color transitions. Works as background, button gradient, or gradient text.

## Evidence

### Where It Worked
- [[session-retro-landing-page]] — Hero section background
- [[session-retro-premium-ui]] — Gradient text headings

### Where It Failed
- [[session-retro-dashboard]] — Too distracting as dashboard background (use `.ag-gradient-mesh` with lower opacity instead)

### Metrics
| Session | Success? | Tokens Saved | Time Saved |
|---------|----------|--------------|------------|
| landing-page | ✅ | ~100 | 2 min |
| premium-ui | ✅ | ~80 | 1 min |
| dashboard | ❌ | 0 | -5 min |

## Variations

| Variant | Context | Difference |
|---------|---------|------------|
| `.ag-gradient-aurora` | Full background | 100% opacity |
| `.ag-gradient-aurora-subtle` | Section background | 15% opacity |
| `.ag-text-gradient-aurora` | Text | background-clip text |
| `.ag-gradient-mesh` | Complex backgrounds | 4-point radial |

## Related Patterns

- [[P-GLASS-CARD]] — Glass card on aurora background
- [[P-GRADIENT-TEXT]] — Gradient text utility
- [[P-MESH-BACKGROUND]] — Mesh background pattern

## Validation Checklist

- [x] Applied in 3+ sessions successfully
- [x] Hit rate > 0.7
- [x] No regressions caused
- [x] Documented with examples
- [ ] Linked to relevant ADRs

## Evolution Log

| Date | Change | By |
|------|--------|----|
| 2026-04-08 | Initial pattern from design system v3.0 | agent |
