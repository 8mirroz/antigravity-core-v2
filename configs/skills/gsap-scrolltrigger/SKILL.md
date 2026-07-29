---
name: gsap-scrolltrigger
description: Official GSAP skill for ScrollTrigger — scroll-driven animation, pinning, scrub, toggleActions, callbacks, ScrollTrigger.matchMedia(), ScrollTrigger.refresh(). Use when creating scroll animations, sticky/pinned sections, parallax, progress bars, or scroll choreography.
license: MIT
---

# GSAP ScrollTrigger

## When to Use This Skill

Apply when animating elements based on scroll position, pinning elements while scrolling, scrubbing animations along scroll progress, or building parallax/storytelling interfaces.

**Important Note:** Register ScrollTrigger first: `gsap.registerPlugin(ScrollTrigger);`.

## Core Configuration

```javascript
gsap.registerPlugin(ScrollTrigger);

gsap.to(".box", {
  x: 500,
  scrollTrigger: {
    trigger: ".box",
    start: "top 80%",       // when top of trigger hits 80% of viewport
    end: "bottom 20%",      // when bottom of trigger hits 20% of viewport
    scrub: true,            // smooth 1:1 scrub or number in seconds (e.g. 1)
    pin: true,              // pin element during animation
    markers: false,         // debug markers
    toggleActions: "play pause resume reset" // onEnter onLeave onEnterBack onLeaveBack
  }
});
```

## toggleActions Syntax

4 keywords representing action on: `onEnter onLeave onEnterBack onLeaveBack`

Allowed values: `"play"`, `"pause"`, `"resume"`, `"reverse"`, `"restart"`, `"reset"`, `"complete"`, `"none"`.

Example: `toggleActions: "play reverse play reverse"`

## Pinning & Scrubbing

```javascript
const tl = gsap.timeline({
  scrollTrigger: {
    trigger: ".hero-section",
    start: "top top",
    end: "+=1000",          // scroll 1000px while pinned
    scrub: 1,               // 1-second smooth scrubbing lag
    pin: true,
    pinSpacing: true        // adds padding to push down following content
  }
});

tl.to(".title", { scale: 2 })
  .to(".subtitle", { opacity: 1 }, "<0.2");
```

## Horizontal Scroll & Batching

```javascript
// Batch animations for performance on list items
ScrollTrigger.batch(".card", {
  onEnter: batch => gsap.to(batch, { autoAlpha: 1, y: 0, stagger: 0.15 }),
  onLeave: batch => gsap.to(batch, { autoAlpha: 0, y: -50 })
});
```

## Refresh & Cleanup

- Call `ScrollTrigger.refresh()` after DOM changes or image loads that alter document height.
- In single-page apps / React, kill ScrollTriggers on unmount: `ScrollTrigger.getAll().forEach(t => t.kill());` or use `useGSAP()`.

## Best Practices

- ✅ Attach `scrollTrigger` to the top-level timeline or tween, never to inner tweens of a timeline.
- ✅ Always use `gsap.registerPlugin(ScrollTrigger);`.
- ✅ Prefer `scrub: 1` (or floating number) for smooth physical feel rather than raw `scrub: true`.
- ✅ Use `autoAlpha` for fading in scroll items to prevent invisible layout blockers.
