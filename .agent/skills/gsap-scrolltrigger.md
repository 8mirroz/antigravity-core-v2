# GSAP ScrollTrigger Skill

**Category:** Domain Skill — Motion Systems  
**Version:** 1.0.0  
**Status:** Active  
**Dependencies:** `gsap`, `gsap/ScrollTrigger`, `gsap-animation.md`

---

## When to Activate

Use this skill when ANY of these conditions are true:

- Task requires **scroll-driven animations** (animations tied to scroll position)
- Need **scrub behavior** (animation progress linked to scroll position)
- Need **pin behavior** (element stays fixed while scrolling)
- Building **storytelling sections** (narrative driven scroll experience)
- Need **parallax effects** (elements move at different speeds)
- Task mentions "scroll reveal", "scroll choreography", or "sticky scroll"

**DO NOT activate** if:
- Simple fade-in on scroll (use IntersectionObserver + CSS)
- Lazy loading content (use React.lazy or dynamic import)
- Infinite scroll pagination (use virtualization library)
- Basic show/hide on scroll visibility (use CSS `:target` or IntersectionObserver)

---

## Core Principles

### 1. Always Register ScrollTrigger First
```tsx
import { gsap } from 'gsap';
import { ScrollTrigger } from 'gsap/ScrollTrigger';

// Register once at app entry or component mount
gsap.registerPlugin(ScrollTrigger);
```

### 2. Always Cleanup ScrollTrigger Instances
```tsx
useEffect(() => {
  const ctx = gsap.context(() => {
    const trigger = ScrollTrigger.create({
      trigger: '.element',
      start: 'top center',
      end: 'bottom center',
      animation: gsap.to('.element', { x: 100 }),
    });
  });
  
  return () => ctx.revert(); // Cleanup all ScrollTrigger instances
}, []);
```

### 3. Refresh After Dynamic Content
When content changes dynamically, refresh ScrollTrigger to recalculate positions.

```tsx
useEffect(() => {
  // After content changes
  ScrollTrigger.refresh();
}, [content]);
```

### 4. Respect Reduced Motion
```tsx
const { reduced } = useReducedMotionGate();

useEffect(() => {
  if (reduced) {
    // Show final state immediately
    gsap.set('.element', { opacity: 1, x: 0 });
    return;
  }

  const ctx = gsap.context(() => {
    ScrollTrigger.create({
      trigger: '.element',
      start: 'top center',
      animation: gsap.from('.element', { opacity: 0, x: -50 }),
    });
  });
  
  return () => ctx.revert();
}, [reduced]);
```

---

## Common Patterns

### Pattern 1: Scroll Reveal
```tsx
function ScrollReveal({ children, className }) {
  const ref = useRef<HTMLDivElement>(null);
  const { reduced } = useReducedMotionGate();

  useEffect(() => {
    if (!ref.current || reduced) {
      gsap.set(ref.current, { opacity: 1, y: 0 });
      return;
    }

    const ctx = gsap.context(() => {
      gsap.from(ref.current, {
        opacity: 0,
        y: 50,
        duration: 0.8,
        ease: 'power3.out',
        scrollTrigger: {
          trigger: ref.current,
          start: 'top 80%',
          end: 'top 50%',
          toggleActions: 'play none none reverse',
        },
      });
    });

    return () => ctx.revert();
  }, [reduced]);

  return (
    <div ref={ref} className={className}>
      {children}
    </div>
  );
}
```

### Pattern 2: Scrub Animation
```tsx
function ScrubSection() {
  const ref = useRef<HTMLDivElement>(null);
  const { reduced } = useReducedMotionGate();

  useEffect(() => {
    if (!ref.current || reduced) return;

    const ctx = gsap.context(() => {
      gsap.to('.image', {
        scale: 1.2,
        scrollTrigger: {
          trigger: ref.current,
          start: 'top bottom',
          end: 'bottom top',
          scrub: 1, // Smooth scrubbing with 1s catch-up
        },
      });
    });

    return () => ctx.revert();
  }, [reduced]);

  return (
    <section ref={ref} className="h-screen">
      <div className="image">...</div>
    </section>
  );
}
```

### Pattern 3: Pinned Story Section
```tsx
function PinnedStory() {
  const containerRef = useRef<HTMLDivElement>(null);
  const { reduced } = useReducedMotionGate();

  useEffect(() => {
    if (!containerRef.current || reduced) return;

    const ctx = gsap.context(() => {
      const sections = gsap.utils.toArray('.story-step');
      
      gsap.timeline({
        scrollTrigger: {
          trigger: containerRef.current,
          start: 'top top',
          end: `+=${sections.length * 100}%`,
          pin: true,
          scrub: 1,
        },
      })
      .to('.step-1', { opacity: 0, scale: 0.8 })
      .from('.step-2', { opacity: 0, scale: 1.2 }, '<')
      .to('.step-2', { opacity: 0, scale: 0.8 })
      .from('.step-3', { opacity: 0, scale: 1.2 }, '<');
    });

    return () => ctx.revert();
  }, [reduced]);

  return (
    <div ref={containerRef}>
      <div className="story-step step-1">Step 1</div>
      <div className="story-step step-2">Step 2</div>
      <div className="story-step step-3">Step 3</div>
    </div>
  );
}
```

### Pattern 4: Parallax Effect
```tsx
function ParallaxSection() {
  const ref = useRef<HTMLDivElement>(null);
  const { reduced } = useReducedMotionGate();

  useEffect(() => {
    if (!ref.current || reduced) return;

    const ctx = gsap.context(() => {
      gsap.to('.bg-layer', {
        yPercent: 30,
        ease: 'none',
        scrollTrigger: {
          trigger: ref.current,
          start: 'top bottom',
          end: 'bottom top',
          scrub: true,
        },
      });
    });

    return () => ctx.revert();
  }, [reduced]);

  return (
    <div ref={ref} className="relative overflow-hidden">
      <div className="bg-layer absolute inset-0">...</div>
      <div className="content relative">...</div>
    </div>
  );
}
```

---

## Start/End Syntax

### Position Format
```
start: 'trigger-position viewport-position'
end: 'trigger-position viewport-position'
```

### Common Values
- `top`, `center`, `bottom` — Element edges
- `top+=50` — 50px below top
- `bottom-=100` — 100px above bottom
- `max` — Maximum scroll position

### Viewport Positions
- `top` — Top of viewport
- `center` — Center of viewport
- `bottom` — Bottom of viewport
- `80%` — 80% down from top

### Examples
```tsx
// When element top reaches viewport center
start: 'top center'

// When element center reaches 80% down viewport
start: 'center 80%'

// When element bottom reaches 100px from viewport top
start: 'bottom top+=100'

// Full viewport scroll
start: 'top bottom',
end: 'bottom top'

// Pin for element height
start: 'top top',
end: `+=${elementHeight}`
```

---

## Toggle Actions

Format: `onEnter onLeave onEnterBack onLeaveBack`

| Action | Description |
|--------|-------------|
| `play` | Start animation from beginning |
| `pause` | Pause animation at current position |
| `resume` | Continue animation from paused position |
| `restart` | Restart animation from beginning |
| `complete` | Jump to animation end |
| `reset` | Reset animation to initial state |
| `none` | Do nothing |

### Common Patterns
```tsx
// Play on enter, reverse on leave
toggleActions: 'play none none reverse'

// Play once, no reverse
toggleActions: 'play none none none'

// Restart every time element enters
toggleActions: 'restart reset restart reset'
```

---

## Performance Guidelines

### ScrollTrigger Budget
- **Mobile:** Max 8 ScrollTrigger instances
- **Desktop:** Max 15 ScrollTrigger instances
- **Per viewport:** Max 3 active ScrollTriggers

### Optimization Techniques
1. **Use `scrub: true`** instead of `scrub: 0` for smoother performance
2. **Batch ScrollTriggers** when multiple elements share same trigger
3. **Use `pinSpacing: false`** when pin doesn't need extra space
4. **Avoid complex animations** during scrub (keep tweens simple)
5. **Use `will-change: transform`** sparingly on animated elements

### Anti-Patterns
```tsx
// ❌ WRONG — Too many ScrollTrigger instances
items.map((item) => (
  <ScrollReveal key={item.id}>{item.content}</ScrollReveal>
)); // 20+ instances!

// ✅ CORRECT — Batch with stagger
gsap.from('.item', {
  scrollTrigger: { trigger: '.container', start: 'top center' },
  stagger: 0.1,
  opacity: 0,
  y: 30,
});
```

---

## Debugging

### Enable Markers
```tsx
ScrollTrigger.create({
  trigger: '.element',
  start: 'top center',
  end: 'bottom center',
  markers: true, // Shows start/end markers
});
```

### Common Issues

| Issue | Cause | Solution |
|-------|-------|----------|
| Animation doesn't trigger | Wrong start/end values | Check positions with markers |
| Janky scroll | Complex animation during scrub | Simplify tweens, use transform/opacity |
| Pin offset wrong | Content height changed | Call `ScrollTrigger.refresh()` |
| Memory leak | Missing cleanup | Always use `ctx.revert()` |
| SSR error | Window access during SSR | Wrap in `useEffect` with browser check |

---

## Testing Checklist

Before claiming ScrollTrigger implementation is done:

- [ ] ScrollTrigger registered with `gsap.registerPlugin(ScrollTrigger)`
- [ ] All instances cleaned up on unmount via `ctx.revert()`
- [ ] Respects `prefers-reduced-motion` preference
- [ ] Start/end positions correct across viewport sizes
- [ ] No jank on mid-tier mobile device (55+ FPS)
- [ ] Pin behavior doesn't cause layout shift
- [ ] `ScrollTrigger.refresh()` called after dynamic content changes
- [ ] No nested ScrollTriggers without explicit justification
- [ ] Works correctly with React Strict Mode (double mount)
- [ ] Documented with usage examples and edge cases

---

## Related Skills

- `gsap-animation.md` — Core GSAP patterns and principles
- `gsap-performance-guardrails.md` — Performance optimization techniques
- `gsap-vs-framer-motion.md` — Decision guide for animation library selection

---

## References

- **Capability Spec:** `configs/capabilities/gsap_motion.yaml`
- **Implementation Workflow:** `.agent/workflows/gsap-implementation.md`
- **Motion Package:** `repos/packages/motion-system/`

---

*Skill version: 1.0.0 | Last updated: 2026-04-09*
