---
source: design-memory
category: patterns
date: 2026-04-09
---

# Pattern: useReducedMotionGate hook for all animated components

Extracted the reduced motion gate pattern as a reusable hook. Every animated component MUST use useReducedMotionGate() and check `reduced` state before creating any animation. This pattern was repeated across all 7 motion components and proven effective.

#pattern, #reduced-motion, #a11y, #hook, #accessibility, #gsap, #universal
