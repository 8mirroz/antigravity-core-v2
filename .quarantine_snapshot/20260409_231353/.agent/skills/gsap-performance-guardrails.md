# GSAP Performance Guardrails Skill

**Category:** Superpower — Quality Assurance  
**Version:** 1.0.0  
**Status:** Active  
**Dependencies:** `gsap`, `gsap-animation.md`, `gsap-scrolltrigger.md`

---

## When to Activate

Use this skill when:

- Implementing any GSAP animation in production code
- Reviewing PRs with motion/animation changes
- Debugging jank, FPS drops, or scroll performance issues
- Building scroll-heavy experiences (parallax, pinned sections)
- Optimizing animations for mobile devices
- Setting up performance budgets for motion systems

---

## Performance Budget

### Hard Limits (Enforced by Quality Gates)

| Metric | Mobile | Desktop | Measurement |
|--------|--------|---------|-------------|
| Max simultaneous animations | 5 | 12 | Count of active tweens |
| Max animation duration | 1200ms | 2000ms | Longest single tween |
| Max ScrollTrigger instances | 8 | 15 | Total per page |
| Max main thread blocking | 50ms | 100ms | Long frame time |
| Target FPS | 55 | 60 | Animation smoothness |
| Layout shifts (CLS) | 0 | 0 | Visual stability |

### Soft Limits (Warning, Not Blocking)

| Metric | Threshold | Action |
|--------|-----------|--------|
| Animation density | >3 per viewport | Review necessity |
| Total animation time | >5s per page | Consider reduction |
| Memory usage increase | >10MB | Check for leaks |
| Bundle size increase | >50KB gzipped | Consider code splitting |

---

## GPU-Accelerated Properties

### ✅ Safe to Animate (Compositor Thread)
These properties **do not** trigger layout or paint:

```tsx
// GOOD — GPU-accelerated
gsap.to('.element', {
  x: 100,           // transform: translateX
  y: 50,            // transform: translateY
  z: 20,            // transform: translateZ
  scale: 1.2,       // transform: scale
  rotation: 45,     // transform: rotate
  opacity: 0.8,     // opacity (composite only)
  transformPerspective: 1000,
});
```

### ❌ Expensive to Animate (Main Thread)
These properties **trigger layout/paint** and cause jank:

```tsx
// BAD — triggers layout recalculation
gsap.to('.element', {
  width: 200,       // LAYOUT
  height: 100,      // LAYOUT
  top: 50,          // LAYOUT
  left: 100,        // LAYOUT
  margin: 20,       // LAYOUT
  padding: 15,      // LAYOUT
  borderWidth: 2,   // LAYOUT
  fontSize: 18,     // LAYOUT
  borderRadius: 10, // PAINT
  boxShadow: '...', // PAINT
  backgroundColor: '#fff', // PAINT
});
```

### Workaround for Expensive Properties
If you MUST animate layout properties:

```tsx
// Use scale instead of width/height
gsap.from('.element', {
  scaleX: 0,  // Instead of width: 0
  scaleY: 0,  // Instead of height: 0
  transformOrigin: 'center center',
});

// Use clip-path for reveal animations
gsap.from('.element', {
  clipPath: 'inset(0 100% 0 0)',  // Reveals left to right
});
```

---

## Common Performance Issues

### Issue 1: Layout Thrashing
**Symptom:** Janky animations, FPS drops  
**Cause:** Reading and writing layout properties in rapid succession

```tsx
// ❌ BAD — forces layout recalculation
function BadComponent() {
  useEffect(() => {
    const height = element.offsetHeight; // Read layout
    gsap.to(element, { height: height * 2 }); // Write layout
  });
}

// ✅ GOOD — use transforms
function GoodComponent() {
  useEffect(() => {
    gsap.to(element, { scaleY: 2, transformOrigin: 'top center' });
  });
}
```

### Issue 2: Too Many ScrollTrigger Instances
**Symptom:** Scroll lag, memory increase  
**Cause:** Creating ScrollTrigger for every list item

```tsx
// ❌ BAD — N ScrollTrigger instances
items.map((item, i) => (
  <div key={item.id}>
    <ScrollReveal>{item.content}</ScrollReveal>
  </div>
));

// ✅ GOOD — Single ScrollTrigger with stagger
useEffect(() => {
  const ctx = gsap.context(() => {
    gsap.from('.list-item', {
      scrollTrigger: {
        trigger: '.list-container',
        start: 'top center',
      },
      opacity: 0,
      y: 30,
      stagger: 0.1,
    });
  });
  return () => ctx.revert();
}, []);
```

### Issue 3: Memory Leaks
**Symptom:** Performance degrades over time, crashes on navigation  
**Cause:** Not cleaning up GSAP contexts and ScrollTriggers

```tsx
// ❌ BAD — no cleanup
useEffect(() => {
  gsap.to('.element', { x: 100 });
  ScrollTrigger.create({ trigger: '.el', animation: tl });
}, []);

// ✅ GOOD — proper cleanup
useEffect(() => {
  const ctx = gsap.context(() => {
    gsap.to('.element', { x: 100 });
    ScrollTrigger.create({ trigger: '.el', animation: tl });
  });
  
  return () => ctx.revert(); // Cleanup everything
}, []);
```

### Issue 4: Excessive Animation Duration
**Symptom:** User waits too long for content, high bounce rate  
**Cause:** Animations longer than necessary

```tsx
// ❌ BAD — too slow
gsap.from('.content', {
  duration: 3.5,  // User waits forever
  opacity: 0,
});

// ✅ GOOD — respect budget
gsap.from('.content', {
  duration: 0.6,  // Within mobile budget
  opacity: 0,
});
```

---

## Optimization Techniques

### 1. Use `will-change` Sparingly
Only apply to elements that are actively animating:

```tsx
// GOOD — temporary optimization
.element-animating {
  will-change: transform, opacity;
}

// BAD — overuse causes memory issues
* {
  will-change: transform;  // Don't do this!
}
```

### 2. Batch DOM Reads/Writes
Use `gsap.utils.toArray()` and batch operations:

```tsx
// GOOD — batched
const elements = gsap.utils.toArray('.item');
gsap.set(elements, { opacity: 0 }); // Single batch operation
gsap.to(elements, { opacity: 1, stagger: 0.1 });

// BAD — individual operations
elements.forEach(el => {
  gsap.set(el, { opacity: 0 });
  gsap.to(el, { opacity: 1 });
});
```

### 3. Debounce Scroll Events
If listening to scroll manually:

```tsx
import { debounce } from 'gsap/utils';

const handleScroll = debounce(() => {
  // Expensive operation
}, 100);

window.addEventListener('scroll', handleScroll);
```

### 4. Use `force3D: true` for Complex 3D
```tsx
gsap.to('.element', {
  rotationX: 45,
  rotationY: 30,
  force3D: true, // Forces GPU rendering
});
```

### 5. Code Split GSAP Plugins
Only import plugins you need:

```tsx
// GOOD — tree-shakable
import { gsap } from 'gsap';
import { ScrollTrigger } from 'gsap/ScrollTrigger';
import { Draggable } from 'gsap/Draggable';

gsap.registerPlugin(ScrollTrigger, Draggable);

// BAD — imports everything
import 'gsap/all';
```

---

## Performance Monitoring

### Runtime Performance Check
```tsx
// Monitor FPS during animations
function monitorPerformance() {
  let lastTime = performance.now();
  let frames = 0;
  
  function checkFPS(currentTime: number) {
    frames++;
    const delta = currentTime - lastTime;
    
    if (delta >= 1000) {
      const fps = Math.round((frames * 1000) / delta);
      console.log(`[Motion] FPS: ${fps}`);
      frames = 0;
      lastTime = currentTime;
    }
    
    requestAnimationFrame(checkFPS);
  }
  
  requestAnimationFrame(checkFPS);
}
```

### Memory Leak Detection
```tsx
// Track ScrollTrigger count
function logScrollTriggerCount() {
  const triggers = ScrollTrigger.getAll();
  console.log(`[Motion] Active ScrollTriggers: ${triggers.length}`);
  
  if (triggers.length > 15) {
    console.warn('[Motion] Excessive ScrollTrigger instances!');
  }
}
```

---

## Quality Gate Checks

These checks run automatically in CI/CD pipeline:

### Static Analysis
```bash
# Check for unsafe GSAP usage
scripts/check_gsap_usage.sh

# Find missing cleanup patterns
scripts/audit_motion_quality.sh
```

### Runtime Checks
```bash
# Performance snapshot
scripts/validate_motion_performance.sh

# Reduced motion compliance
scripts/check_reduced_motion.sh
```

### Manual Review
See `configs/checklists/gsap_motion_review.md` for human review checklist.

---

## Anti-Patterns Summary

| Anti-Pattern | Impact | Solution |
|--------------|--------|----------|
| Animating width/height/top/left | Layout thrashing | Use transform properties |
| No cleanup on unmount | Memory leaks | Always use ctx.revert() |
| Too many ScrollTriggers | Scroll lag | Batch with stagger |
| Long animation durations | Poor UX | Keep under budget |
| Missing reduced motion check | Accessibility fail | Check preference first |
| Direct window access in render | SSR errors | Wrap in useEffect |
| will-change everywhere | Memory bloat | Apply only when animating |
| Nested ScrollTriggers | Unpredictable behavior | Flatten to single trigger |

---

## Testing Checklist

Before claiming animation is production-ready:

- [ ] Only transforms and opacity animated (no layout properties)
- [ ] FPS >= 55 on mid-tier mobile device emulation
- [ ] No memory leaks after 10 mount/unmount cycles
- [ ] ScrollTrigger count within budget (<8 mobile, <15 desktop)
- [ ] No layout shifts during animation (CLS = 0)
- [ ] Reduced motion preference respected
- [ ] Cleanup runs correctly on unmount
- [ ] No main thread blocking >50ms (mobile) / >100ms (desktop)
- [ ] Code-split GSAP plugins (only import what's needed)
- [ ] Performance documented in component README

---

## Related Skills

- `gsap-animation.md` — Core GSAP patterns and principles
- `gsap-scrolltrigger.md` — Scroll-specific patterns and best practices
- `gsap-vs-framer-motion.md` — Decision guide for animation library selection

---

## References

- **Capability Spec:** `configs/capabilities/gsap_motion.yaml`
- **Performance Budget:** See "perf_budget" section in capability spec
- **Quality Gates:** `configs/checklists/gsap_motion_review.md`

---

*Skill version: 1.0.0 | Last updated: 2026-04-09*
