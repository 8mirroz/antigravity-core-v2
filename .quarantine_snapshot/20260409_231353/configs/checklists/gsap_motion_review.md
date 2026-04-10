# GSAP Motion Review Checklist

**Version:** 1.0.0  
**Status:** Active  
**Applies to:** All GSAP-powered components and features

---

## Purpose

Standardized review checklist for GSAP motion implementations.
Use during code review, self-check before PR, and audit processes.

---

## 1. Animation Purpose

- [ ] Animation has clear UX justification (not purely decorative)
- [ ] Animation guides user attention or provides feedback
- [ ] Animation doesn't slow down task completion
- [ ] Animation value documented in component README

**Questions:**
- What problem does this animation solve?
- Would the UX suffer without this animation?
- Is there a lighter-weight solution (CSS, Framer Motion)?

---

## 2. Code Quality

### Patterns
- [ ] Uses `gsap.context()` for all animations
- [ ] Cleanup function returns `ctx.revert()`
- [ ] Uses approved wrappers from `@antigravity/motion-system`
- [ ] Follows patterns from `.agent/skills/gsap-animation.md`

### SSR Safety
- [ ] No window/document access outside useEffect
- [ ] `'use client'` directive present for client-only components
- [ ] SSR fallback markup is meaningful (not empty div)
- [ ] Dynamic import used for heavy GSAP plugins

### Reduced Motion
- [ ] Checks `prefers-reduced-motion` before animation
- [ ] Shows meaningful final state when motion reduced
- [ ] User can override system preference
- [ ] Reduced motion behavior documented

### Performance
- [ ] Only animates `transform` and `opacity` (no layout properties)
- [ ] Uses design token durations (no magic numbers)
- [ ] Animation count within budget (5 mobile / 12 desktop)
- [ ] ScrollTrigger count within budget (8 mobile / 15 desktop)
- [ ] Duration within budget (1200ms mobile / 2000ms desktop)

### Accessibility
- [ ] Keyboard navigation works during/after animation
- [ ] Focus indicators visible (not obscured)
- [ ] Screen reader announces animated content
- [ ] No flashing content (>3 flashes/second)
- [ ] No vestibular triggers (large movement toward user)

---

## 3. Testing

### Unit Tests
- [ ] Component renders without GSAP (reduced motion mode)
- [ ] Cleanup runs on unmount (no memory leaks)
- [ ] SSR rendering works (no window/document errors)

### Integration Tests
- [ ] ScrollTrigger lifecycle tested (mount → scroll → unmount)
- [ ] Timeline coordination tested (stagger timing correct)
- [ ] User interaction tested (pause/resume via keyboard)

### Performance Tests
- [ ] FPS measured on mid-tier mobile (target: 55+)
- [ ] Main thread blocking measured (target: <50ms mobile)
- [ ] Layout shift check (target: CLS = 0)
- [ ] Memory leak test (10 mount/unmount cycles)

### Accessibility Tests
- [ ] Tab order verified
- [ ] Screen reader test (VoiceOver or NVDA)
- [ ] Reduced motion behavior verified
- [ ] Focus order logical during/after animations

---

## 4. Documentation

- [ ] Component has README with purpose statement
- [ ] Usage examples provided with code snippets
- [ ] Props documented with types and defaults
- [ ] Performance characteristics documented
- [ ] Accessibility notes explain behavior
- [ ] Edge cases documented

---

## 5. Governance

### Decision Justification
- [ ] GSAP chosen over CSS/Framer Motion with reasoning
- [ ] Task classified with motion requirement
- [ ] Capability spec consulted (`configs/capabilities/gsap_motion.yaml`)
- [ ] Relevant skills activated

### Standards Compliance
- [ ] Uses approved animation pattern (not ad-hoc)
- [ ] Design tokens used for durations/easing
- [ ] Component exported from motion-system package
- [ ] UI_TOKENS_CACHE updated if new pattern

---

## 6. Visual Quality

- [ ] Animation timing feels natural (not too fast/slow)
- [ ] Easing is appropriate for context
- [ ] Stagger timing creates clear hierarchy
- [ ] No visual glitches or jank
- [ ] Consistent with design system motion patterns
- [ ] Tested on desktop and mobile viewports

---

## Review Summary

### Critical Issues (Blocking)
```
List any critical issues that must be fixed before merge:
1. ...
2. ...
```

### Warnings (Technical Debt)
```
List warnings that can be addressed later:
1. ...
2. ...
```

### Approval
```
Reviewer: _________________
Date: ____________________
Status: [ ] Approved  [ ] Changes Requested

Notes:
_________________________________
_________________________________
```

---

*Checklist version: 1.0.0 | Last updated: 2026-04-09*
