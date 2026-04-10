---
source: design-memory
category: components
date: 2026-04-09
---

# Created AnimatedReveal — section entrance animation component

Created AnimatedReveal as the base section-level entrance animation component. Uses gsap.from() with opacity + y offset. Wrapped in gsap.context() for cleanup. Checks useReducedMotionGate before animation.

#component, #reveal, #entrance, #gsap, #motion-system, #production
