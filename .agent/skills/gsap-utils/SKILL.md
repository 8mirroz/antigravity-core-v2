---
name: gsap-utils
description: Official GSAP skill for utility functions — gsap.utils.toArray(), clamp(), mapRange(), snap(), random(), pipe(), unitize(), distribute(), interpolate().
license: MIT
---

# GSAP Utils

## Essential Utility Functions

```javascript
// 1. toArray — convert selector/NodeList to array safely
const cards = gsap.utils.toArray(".card");

// 2. clamp — constrain value within min/max
const clamped = gsap.utils.clamp(0, 100, val);

// 3. mapRange — map value from input range to output range
const opacity = gsap.utils.mapRange(0, 500, 0, 1, scrollY);

// 4. snap — snap value to increment or array of points
const snapTo50 = gsap.utils.snap(50); // snaps 42 -> 50
const snapToValues = gsap.utils.snap([0, 100, 250]);

// 5. random — generate random number or item from array
const randomVal = gsap.utils.random(10, 100, 5); // min, max, snap increment
const randomColor = gsap.utils.random(["red", "blue", "green"]);

// 6. pipe — compose functions together
const transformer = gsap.utils.pipe(
  gsap.utils.clamp(0, 100),
  gsap.utils.mapRange(0, 100, 0, 1)
);

// 7. distribute — calculate values across elements
const getX = gsap.utils.distribute({ base: 0, amount: 500, ease: "power1.in" });
```
