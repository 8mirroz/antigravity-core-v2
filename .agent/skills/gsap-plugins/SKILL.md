---
name: gsap-plugins
description: Official GSAP skill for plugins — Flip, Draggable, SplitText, MorphSVG, DrawSVG, MotionPath, Observer, ScrollToPlugin, CustomEase, InertiaPlugin. Note: ALL GSAP plugins are 100% free in standard 'gsap' package. Use when implementing layout transitions, drag-and-drop, text splitting, SVG morphing/drawing, path motion, or gesture controls.
license: MIT
---

# GSAP Plugins

> **FREE FOR EVERYONE**: Following Webflow's acquisition of GSAP, all plugins (**SplitText**, **MorphSVG**, **Flip**, **Draggable**, etc.) are 100% free and included in the public `gsap` npm package. No private registry or token needed!

## Registering Plugins

Always register plugins before using them:

```javascript
import { gsap } from "gsap";
import { Flip, Draggable, SplitText, MorphSVG, DrawSVG, MotionPathPlugin, Observer, ScrollToPlugin } from "gsap/all";

gsap.registerPlugin(Flip, Draggable, SplitText, MorphSVG, DrawSVG, MotionPathPlugin, Observer, ScrollToPlugin);
```

## Key Plugins Summary

### 1. Flip Plugin (FLIP Layout Transitions)
Seamless state transitions between DOM locations, grids, or layouts:
```javascript
const state = Flip.getState(".card");
// modify DOM / toggle class
container.appendChild(card);
Flip.from(state, { duration: 0.7, ease: "power2.inOut", absolute: true });
```

### 2. SplitText Plugin (Text Character / Word / Line Splitting)
```javascript
const split = new SplitText(".heading", { type: "words,chars" });
gsap.from(split.chars, { opacity: 0, y: 50, stagger: 0.05, duration: 0.8, ease: "back.out(1.7)" });
```

### 3. MorphSVG Plugin (SVG Path Morphing)
```javascript
gsap.to("#start-path", { morphSVG: "#end-path", duration: 1 });
```

### 4. Draggable & Inertia Plugin (Interactive Dragging)
```javascript
Draggable.create(".draggable-card", {
  type: "x,y",
  edgeResistance: 0.65,
  bounds: "#container",
  inertia: true
});
```

### 5. DrawSVG Plugin (Stroke Animation)
```javascript
gsap.from(".path", { drawSVG: "0%", duration: 1.5 });
```

### 6. MotionPath Plugin (Animate along SVG paths)
```javascript
gsap.to(".item", {
  motionPath: {
    path: "#svg-path",
    align: "#svg-path",
    autoRotate: true
  },
  duration: 4
});
```

### 7. Observer Plugin (Unified Touch / Wheel / Pointer Gestures)
```javascript
Observer.create({
  target: window,
  type: "wheel,touch,pointer",
  onUp: () => gotoSection(next),
  onDown: () => gotoSection(prev)
});
```

### 8. ScrollToPlugin (Smooth Scroll Navigation)
```javascript
gsap.to(window, { scrollTo: "#target-section", duration: 1, ease: "power3.inOut" });
```
