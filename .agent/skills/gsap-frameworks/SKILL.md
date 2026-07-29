---
name: gsap-frameworks
description: Official GSAP skill for Vue, Svelte, Nuxt, Next.js, Astro. Covers lifecycle hooks, SSR guards, component teardown, and framework-agnostic GSAP usage.
license: MIT
---

# GSAP Frameworks Integration (Vue, Svelte, Nuxt, Astro)

## Vue 3 / Nuxt 3

```vue
<script setup>
import { ref, onMounted, onUnmounted } from 'vue';
import { gsap } from 'gsap';

const mainRef = ref(null);
let ctx;

onMounted(() => {
  ctx = gsap.context(() => {
    gsap.to('.card', { y: -20, stagger: 0.1 });
  }, mainRef.value);
});

onUnmounted(() => {
  ctx && ctx.revert();
});
</script>
```

## Svelte 4 / SvelteKit

```svelte
<script>
  import { onMount } from 'svelte';
  import { gsap } from 'gsap';

  let container;

  onMount(() => {
    const ctx = gsap.context(() => {
      gsap.to('.item', { opacity: 1, y: 0 });
    }, container);

    return () => ctx.revert();
  });
</script>

<div bind:this={container}>
  <div class="item">Svelte Item</div>
</div>
```

## SSR & Astro Safety

Always wrap GSAP calls in lifecycle hooks (`onMounted`, `onMount`) or check:
```javascript
if (typeof window !== 'undefined') {
  // GSAP animations
}
```
