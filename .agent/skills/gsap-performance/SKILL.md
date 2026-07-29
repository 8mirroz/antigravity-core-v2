---
name: gsap-performance
description: Official GSAP performance optimization skill — 60fps performance, hardware acceleration, avoiding layout thrashing (reflows), force3D, ticker tuning, will-change management.
license: MIT
---

# GSAP Performance & Guardrails (60 FPS)

## Core Performance Rules

1. **Transform vs Layout Properties**:
   - ❌ Never animate `top`, `left`, `width`, `height`, `margin`, `padding` (causes layout reflow / thrashing).
   - ✅ Always animate transform aliases: `x`, `y`, `scale`, `rotation`, `xPercent`, `yPercent` (GPU accelerated).

2. **Opacity & Visibility**:
   - ✅ Use `autoAlpha` instead of `opacity`. `autoAlpha: 0` sets `visibility: hidden` when opacity hits 0, preventing hidden elements from stealing pointer events and reducing paint costs.

3. **Hardware Acceleration**:
   - GSAP automatically manages `force3D: "auto"` (promotes elements to GPU layer during animation, releases layer after).
   - Set `force3D: true` explicitly on long-running or continuous animations.

4. **Will-Change Management**:
   - Do NOT apply CSS `will-change` statically to hundreds of elements (eats VRAM).
   - Let GSAP manage GPU acceleration dynamically.

5. **GSAP Ticker**:
   - Sync custom rendering (Canvas/WebGL/Three.js) to GSAP's ticker:
   ```javascript
   gsap.ticker.add((time, deltaTime, frame) => {
     renderer.render(scene, camera);
   });
   ```
