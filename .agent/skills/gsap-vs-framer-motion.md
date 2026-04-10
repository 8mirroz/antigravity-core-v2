# GSAP vs Framer Motion Decision Guide

**Category:** Superpower — Architecture Decision  
**Version:** 1.0.0  
**Status:** Active  
**Dependencies:** `gsap`, `framer-motion`, `gsap-animation.md`

---

## When to Activate

Use this skill when:

- Choosing animation library for a new component or feature
- Evaluating whether to migrate existing animations
- Reviewing architecture decisions for motion systems
- Task involves animation but doesn't specify which library

---

## Decision Tree

```
Need animation?
    │
    ├── Simple hover/focus/transition?
    │   └── YES → Use CSS (zero JS cost)
    │
    ├── State-driven UI animation?
    │   (component appearance depends React state)
    │   └── YES → Use Framer Motion
    │
    ├── Scroll-driven animation?
    │   (animation progress tied to scroll position)
    │   └── YES → Use GSAP ScrollTrigger
    │
    ├── Multi-element choreography?
    │   (precise timing coordination between elements)
    │   └── YES → Use GSAP timelines
    │
    ├── Premium/cinematic motion?
    │   (hero sections, storytelling, luxury UX)
    │   └── YES → Use GSAP
    │
    └── Complex interaction pattern?
        (magnetic buttons, parallax, pinned sections)
        └── YES → Use GSAP
```

---

## GSAP — When It's the Right Choice

### Strengths
- **Timeline orchestration** — Precise control over multi-element sequences
- **ScrollTrigger** — Best-in-class scroll-driven animations
- **Performance** — Highly optimized, GPU-accelerated by default
- **Plugin ecosystem** — SplitText, MorphSVG, DrawSVG, etc.
- **Easing control** — Custom eases, elastic, bounce, back, etc.
- **Cross-browser** — Works consistently across all browsers
- **Framework agnostic** — Same API in React, Vue, vanilla JS

### Best For
| Use Case | Example | Why GSAP |
|----------|---------|----------|
| Hero sequences | Landing page entrance | Timeline choreography |
| Scroll storytelling | Product feature walkthrough | ScrollTrigger + pin |
| Stagger reveals | Card grid animations | Built-in stagger support |
| Text animations | Character-by-character reveal | SplitText plugin |
| Parallax effects | Multi-layer depth | Scrub + performance |
| Magnetic buttons | Cursor-following physics | Precise easing control |
| Pinned sections | Scroll-driven narratives | Pin + scrub behavior |
| Morphing shapes | Logo transformations | MorphSVG plugin |

### Code Example
```tsx
// GSAP — Timeline choreography
useEffect(() => {
  const ctx = gsap.context(() => {
    const tl = gsap.timeline();
    
    tl.from('.title', { opacity: 0, y: 30, duration: 0.6 })
      .from('.subtitle', { opacity: 0, y: 20, duration: 0.5 }, '-=0.3')
      .from('.cta', { opacity: 0, scale: 0.9, duration: 0.4 }, '-=0.2')
      .from('.features', { opacity: 0, stagger: 0.1 }, '-=0.1');
  });
  
  return () => ctx.revert();
}, []);
```

---

## Framer Motion — When It's the Right Choice

### Strengths
- **Declarative API** — Animate prop directly in JSX
- **State-driven** — Automatic transitions on state change
- **Variants** — Reusable animation definitions
- **Layout animations** — Automatic FLIP animations
- **Drag gestures** — Built-in drag with physics
- **Server-safe** — Works without window checks
- **React-native** — Same API across platforms

### Best For
| Use Case | Example | Why Framer Motion |
|----------|---------|-------------------|
| Page transitions | Route changes | Declarative AnimatePresence |
| Modal/dialog | Open/close animation | Simple props-based API |
| List reordering | Drag and drop lists | Layout animations |
| Micro-interactions | Button press feedback | WhileTap/whileHover props |
| State-driven UI | Toggle on/off states | Variants system |
| Gestures | Swipe, drag, pan | Built-in gesture handling |
| Simple reveals | Fade in on mount | Easy `<motion.div>` API |

### Code Example
```tsx
// Framer Motion — State-driven
function Modal({ isOpen, onClose }) {
  return (
    <AnimatePresence>
      {isOpen && (
        <motion.div
          initial={{ opacity: 0, scale: 0.9 }}
          animate={{ opacity: 1, scale: 1 }}
          exit={{ opacity: 0, scale: 0.9 }}
          transition={{ duration: 0.2 }}
        >
          Modal content
        </motion.div>
      )}
    </AnimatePresence>
  );
}
```

---

## CSS — When It's Enough

### Strengths
- **Zero JS cost** — No runtime overhead
- **Browser native** — Optimized by browser engine
- **Accessible by default** — Respects reduced motion automatically
- **No dependencies** — No bundle size impact
- **Server-safe** — No window/document issues

### Best For
| Use Case | Example | Why CSS |
|----------|---------|---------|
| Hover states | Button color change | Simple :hover pseudo |
| Focus rings | Input focus outline | :focus-visible |
| Loading spinners | Rotating circle | @keyframes spin |
| Simple fades | Tooltip show/hide | opacity transition |
| Transitions | Nav expand/collapse | transition property |
| Pulse effects | Notification badge | @keyframes pulse |

### Code Example
```css
/* CSS — Simple transition */
.button {
  transition: background-color 0.2s ease, transform 0.1s ease;
}

.button:hover {
  background-color: #1a1a1a;
  transform: translateY(-2px);
}

@keyframes spin {
  to { transform: rotate(360deg); }
}

.spinner {
  animation: spin 1s linear infinite;
}
```

---

## Comparison Matrix

| Feature | CSS | Framer Motion | GSAP |
|---------|-----|---------------|------|
| **Learning Curve** | Easy | Medium | Medium-Hard |
| **Bundle Size** | 0 KB | ~30 KB | ~25 KB (core) |
| **Performance** | Best | Good | Best |
| **Scroll Animations** | Limited | Possible | Best |
| **Timeline Control** | No | Limited | Best |
| **State-Driven** | No | Best | Possible |
| **Stagger Support** | Manual | Good | Best |
| **Custom Easing** | Limited | Good | Best |
| **SSR Safety** | Best | Best | Requires care |
| **Plugin Ecosystem** | N/A | Small | Large |
| **Cross-Framework** | Yes | React-only | Yes |
| **Accessibility** | Automatic | Manual | Manual |

---

## Migration Guide

### From CSS to GSAP
When CSS isn't enough (need timeline control, scroll-driven, etc.):

```tsx
// BEFORE — CSS
.element {
  transition: transform 0.3s ease;
}
.element:hover {
  transform: translateY(-10px);
}

// AFTER — GSAP (when need more control)
useEffect(() => {
  const ctx = gsap.context(() => {
    element.addEventListener('mouseenter', () => {
      gsap.to(element, { y: -10, duration: 0.3, ease: 'power2.out' });
    });
    element.addEventListener('mouseleave', () => {
      gsap.to(element, { y: 0, duration: 0.5, ease: 'elastic.out(1, 0.5)' });
    });
  });
  return () => ctx.revert();
}, []);
```

### From Framer Motion to GSAP
When Framer Motion isn't enough (need scroll, complex timelines):

```tsx
// BEFORE — Framer Motion
<motion.div
  initial={{ opacity: 0, y: 20 }}
  animate={{ opacity: 1, y: 0 }}
  transition={{ duration: 0.6 }}
/>

// AFTER — GSAP (when need scroll-driven or timeline)
useEffect(() => {
  const ctx = gsap.context(() => {
    gsap.from(element, {
      opacity: 0,
      y: 20,
      duration: 0.6,
      scrollTrigger: {
        trigger: element,
        start: 'top 80%',
      },
    });
  });
  return () => ctx.revert();
}, []);
```

### From GSAP to Framer Motion
When GSAP is overkill (simple state-driven transitions):

```tsx
// BEFORE — GSAP (overkill for simple state change)
useEffect(() => {
  gsap.to(element, { 
    opacity: isOpen ? 1 : 0, 
    duration: 0.2 
  });
}, [isOpen]);

// AFTER — Framer Motion (simpler for state-driven)
<motion.div
  animate={{ opacity: isOpen ? 1 : 0 }}
  transition={{ duration: 0.2 }}
/>
```

---

## Common Mistakes

### Mistake 1: Using GSAP for Simple Hover States
```tsx
// ❌ OVERKILL — GSAP for hover
useEffect(() => {
  element.addEventListener('mouseenter', () => {
    gsap.to(element, { backgroundColor: '#1a1a1a' });
  });
}, []);

// ✅ BETTER — CSS
.button:hover {
  background-color: #1a1a1a;
  transition: background-color 0.2s ease;
}
```

### Mistake 2: Using CSS for Scroll Timeline
```css
/* ❌ IMPOSSIBLE — CSS can't do scroll-linked animations well */
/* Need JS solution */
```

```tsx
// ✅ CORRECT — GSAP ScrollTrigger
useEffect(() => {
  const ctx = gsap.context(() => {
    gsap.to(element, {
      x: 100,
      scrollTrigger: {
        trigger: element,
        scrub: true,
      },
    });
  });
  return () => ctx.revert();
}, []);
```

### Mistake 3: Using Framer Motion for Complex Timeline
```tsx
// ❌ CUMBERSOME — Framer Motion for multi-element timeline
<AnimatePresence>
  <motion.div /* 10 different props */ />
  <motion.div /* 10 different props */ />
  <motion.div /* 10 different props */ />
</AnimatePresence>

// ✅ CLEANER — GSAP timeline
useEffect(() => {
  const ctx = gsap.context(() => {
    const tl = gsap.timeline();
    tl.from('.el1', { ... })
      .from('.el2', { ... }, '-=0.2')
      .from('.el3', { ... }, '-=0.1');
  });
  return () => ctx.revert();
}, []);
```

---

## Decision Checklist

Before implementing animation, answer:

1. **Is this a simple hover/focus state?**
   - YES → Use CSS
   - NO → Continue

2. **Is the animation driven by React state changes?**
   - YES → Use Framer Motion
   - NO → Continue

3. **Does the animation depend on scroll position?**
   - YES → Use GSAP
   - NO → Continue

4. **Are multiple elements animating with coordinated timing?**
   - YES → Use GSAP
   - NO → Use Framer Motion

5. **Does this require premium/cinematic quality?**
   - YES → Use GSAP
   - NO → Use Framer Motion or CSS

6. **Does the user have reduced motion enabled?**
   - YES → Skip animation regardless of choice
   - NO → Proceed with chosen library

---

## Related Skills

- `gsap-animation.md` — Core GSAP patterns and principles
- `gsap-scrolltrigger.md` — Scroll-specific patterns and best practices
- `gsap-performance-guardrails.md` — Performance optimization techniques
- `ui-premium` — Premium UI implementation patterns

---

## References

- **Capability Spec:** `configs/capabilities/gsap_motion.yaml`
- **Decision Rules:** See "activation_rules" section in capability spec
- **Design Tokens:** `repos/packages/design-system/data/UI_TOKENS_CACHE.json`

---

*Skill version: 1.0.0 | Last updated: 2026-04-09*
