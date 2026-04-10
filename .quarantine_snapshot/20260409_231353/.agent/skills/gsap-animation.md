# GSAP Animation Skill

**Category:** Domain Skill — Motion Systems  
**Version:** 1.0.0  
**Status:** Active  
**Dependencies:** `gsap`, `@gsap/react`, `configs/capabilities/gsap_motion.yaml`

---

## When to Activate

Use this skill when ANY of these conditions are true:

- Task requires **timeline choreography** (multi-element animations with coordinated timing)
- Task mentions "stagger", "sequence", or "ordered reveal"
- Need **precise easing control** beyond CSS capabilities
- Building **hero sections**, **onboarding flows**, or **premium UI transitions**
- Task requires **animation composition** (multiple properties animated together)
- Design tokens specify `style: "Motion Premium (GSAP)"`

**DO NOT activate** if:
- Simple hover/focus transitions (use CSS)
- Basic fade/slide on scroll (use IntersectionObserver + CSS)
- Loading spinners or progress indicators (use CSS keyframes)
- Enterprise/admin UI with minimal motion requirements

---

## Core Principles

### 1. SSR Safety First
GSAP relies on browser APIs. Never access `window`, `document`, or DOM nodes during server rendering.

```tsx
// ❌ WRONG — breaks SSR
import { gsap } from 'gsap';
gsap.to('.element', { x: 100 });

// ✅ CORRECT — client-side only
'use client';

import { useEffect, useRef } from 'react';
import { gsap } from 'gsap';

export function AnimatedElement() {
  const ref = useRef<HTMLDivElement>(null);

  useEffect(() => {
    if (!ref.current || typeof window === 'undefined') return;
    
    gsap.to(ref.current, { x: 100, duration: 1 });
  }, []);

  return <div ref={ref}>Content</div>;
}
```

### 2. Use gsap.context() for Cleanup
Always wrap GSAP animations in `gsap.context()` for automatic cleanup and React Strict Mode compatibility.

```tsx
useEffect(() => {
  const ctx = gsap.context(() => {
    // All GSAP animations here
    gsap.to('.box', { x: 100 });
    gsap.to('.circle', { y: 50, delay: 0.2 });
  }, component); // Scope to component
  
  return () => ctx.revert(); // Cleanup on unmount
}, []);
```

### 3. Check Reduced Motion Respect User Preferences
Always check `prefers-reduced-motion` before animating.

```tsx
import { useReducedMotionGate } from '@antigravity/motion-system';

function Component() {
  const { reduced } = useReducedMotionGate();

  useEffect(() => {
    if (reduced) {
      // Skip animation, show final state
      gsap.set('.element', { opacity: 1, y: 0 });
      return;
    }

    // Full animation
    gsap.from('.element', { opacity: 0, y: 20, duration: 0.6 });
  }, [reduced]);

  return <div className="element">Content</div>;
}
```

### 4. Use Design Token Durations
Never hardcode animation durations. Use design tokens.

```tsx
// ❌ WRONG — magic number
gsap.to('.element', { duration: 0.45 });

// ✅ CORRECT — design token
const TOKENS = {
  duration: {
    fast: 0.2,
    normal: 0.4,
    slow: 0.7,
    cinematic: 1.2,
  },
  easing: {
    smooth: 'power3.out',
    bounce: 'back.out(1.7)',
    elastic: 'elastic.out(1, 0.3)',
  }
};

gsap.to('.element', { 
  duration: TOKENS.duration.normal,
  ease: TOKENS.easing.smooth
});
```

---

## Common Patterns

### Pattern 1: Basic Timeline
```tsx
import { gsap } from 'gsap';

useEffect(() => {
  const ctx = gsap.context(() => {
    const tl = gsap.timeline({ defaults: { ease: 'power3.out' } });
    
    tl.from('.title', { opacity: 0, y: 30, duration: 0.6 })
      .from('.subtitle', { opacity: 0, y: 20, duration: 0.5 }, '-=0.3')
      .from('.cta', { opacity: 0, scale: 0.9, duration: 0.4 }, '-=0.2');
  });
  
  return () => ctx.revert();
}, []);
```

### Pattern 2: Stagger Reveal
```tsx
useEffect(() => {
  const ctx = gsap.context(() => {
    gsap.from('.list-item', {
      opacity: 0,
      y: 20,
      stagger: 0.1,
      duration: 0.5,
      ease: 'power2.out',
    });
  });
  
  return () => ctx.revert();
}, []);
```

### Pattern 3: Text Split Reveal
```tsx
import { SplitText } from 'gsap/SplitText';

useEffect(() => {
  gsap.registerPlugin(SplitText);
  
  const ctx = gsap.context(() => {
    const split = new SplitText('.text', { type: 'chars,words' });
    
    gsap.from(split.chars, {
      opacity: 0,
      y: 50,
      rotateX: -90,
      stagger: 0.02,
      duration: 0.6,
      ease: 'back.out(1.7)',
    });
  });
  
  return () => ctx.revert();
}, []);
```

### Pattern 4: Hover Interaction
```tsx
function MagneticButton({ children }) {
  const buttonRef = useRef<HTMLButtonElement>(null);

  const handleMouseMove = (e: React.MouseEvent) => {
    if (!buttonRef.current) return;
    
    const rect = buttonRef.current.getBoundingClientRect();
    const x = e.clientX - rect.left - rect.width / 2;
    const y = e.clientY - rect.top - rect.height / 2;
    
    gsap.to(buttonRef.current, {
      x: x * 0.3,
      y: y * 0.3,
      duration: 0.3,
      ease: 'power2.out',
    });
  };

  const handleMouseLeave = () => {
    gsap.to(buttonRef.current, {
      x: 0,
      y: 0,
      duration: 0.5,
      ease: 'elastic.out(1, 0.5)',
    });
  };

  return (
    <button
      ref={buttonRef}
      onMouseMove={handleMouseMove}
      onMouseLeave={handleMouseLeave}
    >
      {children}
    </button>
  );
}
```

---

## Easing Guide

| Easing | Use Case | GSAP String |
|--------|----------|-------------|
| Smooth entrance | Content reveals, fade-ins | `power2.out` |
| Premium feel | Hero animations, CTAs | `power3.out` |
| Bouncy | Playful interactions, buttons | `back.out(1.7)` |
| Elastic | Physics-based, magnetic | `elastic.out(1, 0.3)` |
| Smooth exit | Content dismissal | `power2.in` |
| Linear | Progress bars, loaders | `none` |

**Rule:** Default to `power3.out` for premium motion. Only use custom easing when justified.

---

## Anti-Patterns

### ❌ Direct GSAP Import Without Wrapper
```tsx
// WRONG — no SSR protection, no cleanup
import { gsap } from 'gsap';
gsap.to('.element', { x: 100 });
```

### ❌ Timeline Without Reduced Motion Check
```tsx
// WRONG — ignores user preferences
useEffect(() => {
  gsap.from('.element', { opacity: 0, duration: 1 });
}, []);
```

### ❌ ScrollTrigger Without Cleanup
```tsx
// WRONG — memory leak on unmount
useEffect(() => {
  ScrollTrigger.create({
    trigger: '.element',
    animation: gsap.to('.element', { x: 100 }),
  });
  // No cleanup!
}, []);
```

### ❌ Hardcoded Timings
```tsx
// WRONG — magic numbers
gsap.to('.element', { duration: 0.437, ease: 'sine.out' });
```

### ❌ Window Access Before Mount
```tsx
// WRONG — breaks SSR
const width = window.innerWidth;
gsap.to('.element', { x: width });
```

---

## Performance Guidelines

### Animation Budget
- **Mobile:** Max 5 simultaneous animations
- **Desktop:** Max 12 simultaneous animations
- **Duration:** Keep under 1200ms (mobile), 2000ms (desktop)
- **Properties:** Only animate `transform` and `opacity` (GPU-accelerated)

### Avoid
- Animating `width`, `height`, `top`, `left` (causes layout thrashing)
- More than 3 ScrollTrigger instances per viewport
- Nested timelines without justification
- Animations that block user interaction

---

## Testing Checklist

Before claiming a GSAP implementation is done:

- [ ] Component renders without errors in SSR mode
- [ ] Respects `prefers-reduced-motion` system preference
- [ ] Cleanup runs on unmount (no memory leaks)
- [ ] Animation is smooth on mid-tier mobile device (55+ FPS)
- [ ] Keyboard navigation works during and after animation
- [ ] Screen reader announces content correctly
- [ ] No layout shift (CLS = 0)
- [ ] Fallback behavior works if GSAP fails to load
- [ ] Uses design token durations, not magic numbers
- [ ] Documented in component README with usage examples

---

## Related Skills

- `gsap-scrolltrigger.md` — Scroll-specific patterns and best practices
- `gsap-performance-guardrails.md` — Performance optimization techniques
- `gsap-vs-framer-motion.md` — Decision guide for animation library selection
- `ui-premium` — Premium UI implementation patterns
- `design-system-architect` — Design system architecture guidelines

---

## References

- **Capability Spec:** `configs/capabilities/gsap_motion.yaml`
- **Implementation Workflow:** `.agent/workflows/gsap-implementation.md`
- **Motion Package:** `repos/packages/motion-system/`
- **Design Tokens:** `repos/packages/design-system/data/UI_TOKENS_CACHE.json`

---

*Skill version: 1.0.0 | Last updated: 2026-04-09*
