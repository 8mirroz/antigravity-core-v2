---
name: gsap-react
description: Official GSAP skill for React — @gsap/react, useGSAP() hook, scoping refs, cleanup, strict mode, Next.js / Remix SSR safety. Use when animating React components with GSAP to prevent memory leaks and React 18 double-mount bugs.
license: MIT
---

# GSAP React Integration (`useGSAP`)

## Mandatory Package: `@gsap/react`

Always use the official `@gsap/react` hook (`useGSAP`), which handles React 18 strict mode double-mounting, automatic cleanup, and ref scoping automatically!

```bash
npm install gsap @gsap/react
```

## Basic Usage

```jsx
import { useRef } from 'react';
import { gsap } from 'gsap';
import { useGSAP } from '@gsap/react';

gsap.registerPlugin(useGSAP);

export function AnimatedBox() {
  const containerRef = useRef(null);

  useGSAP(() => {
    // Scoped selector: ".box" only looks inside containerRef!
    gsap.to('.box', { x: 200, rotation: 360, duration: 1 });
  }, { scope: containerRef });

  return (
    <div ref={containerRef} className="container">
      <div className="box">Box 1</div>
      <div className="box">Box 2</div>
    </div>
  );
}
```

## React Best Practices

- ✅ Always pass `{ scope: containerRef }` to `useGSAP` for clean selector targeting.
- ✅ Never use `useEffect` without manual `gsap.context()` cleanup; prefer `useGSAP`.
- ✅ For SSR (Next.js/Remix), add `"use client"` or check `typeof window !== 'undefined'`.
- ✅ Store timeline/tween instances in refs if controlled by buttons:
```jsx
const tl = useRef(null);

useGSAP(() => {
  tl.current = gsap.timeline({ paused: true })
    .to('.box', { scale: 1.2, duration: 0.3 });
}, { scope: containerRef });

const handleHover = () => tl.current.play();
```
