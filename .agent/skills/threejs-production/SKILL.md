---
name: threejs-production
description: Production-grade Three.js, React Three Fiber (R3F), and Drei integration skill — including WebGL resource cleanup, performant PBR shaders, dynamic asset loading, responsive sizing, a11y fallbacks, and multi-platform optimizations.
license: MIT
---

# Three.js Production Integration Skill

This skill enforces best practices and requirements for building scalable, high-performance 3D WebGL interfaces using React Three Fiber, Drei, and postprocessing.

## Sub-Skills & Directives

### 1. Pinned Dependencies & Versioning
- Always use version-pinned packages for `three`, `@react-three/fiber`, `@react-three/drei`, and `postprocessing`.
- Run `make vendor-bootstrap` before consulting the local, source-locked cache; verify it with `make verify-vendors`.
- Never use unversioned CDN endpoints (e.g. `unpkg.com/three@latest`) which lead to silent production breakages.

### 2. Official Source Lookup & Provenance
- Resolve Three.js APIs through official documentation ([threejs.org/docs](https://threejs.org/docs/)) or R3F guidelines.
- Never assume pre-release or deprecated features exist (e.g., legacy `THREE.Geometry` class which was removed in r125).
- Register external assets and models with provenance URLs.

### 3. Renderer Lifecycle & GPU Cleanup (Dispose)
- Avoid memory leaks: always release GPU resources when removing elements.
- Call `.dispose()` on:
  - All `BufferGeometry` instances.
  - All `Material` instances.
  - All texture maps (`map`, `normalMap`, `roughnessMap`, etc.).
  - `WebGLRenderer` and `EffectComposer` instances during unmount.
- Hook into React lifecycle or R3F hooks to guarantee disposal.

### 4. Asset Management (glTF)
- Optimize loaded models using `gltf-pipeline` (draco compression) before serving.
- Traverse loaded glTF scenes to apply standard casting/receiving shadows, and materials.
- Implement lazy loading via React Suspense and preloading via `useGLTF.preload(url)`.

### 5. Loading & Error States
- Wrap all 3D Canvas elements in a React `ErrorBoundary` capable of detecting missing WebGL context or shader compile errors.
- Display a descriptive `LoadingFallback` with aria-live updates reflecting loading percentages.

### 6. Performance Budgets
- Cap the renderer device pixel ratio at `Math.min(window.devicePixelRatio, 2)`.
- Use `InstancedMesh` for 50+ identical meshes.
- Avoid compiling materials or instantiating geometries inside the `requestAnimationFrame` loop.
- Throttle raycasting calculations to run once per frame inside the render loop rather than on every mouse event.

### 7. Browser Sizing & Validation
- Bind camera aspect ratios and renderer size to the parent container's size using `ResizeObserver` or container-aware dimensions, rather than hardcoded window dimensions.
- Test interactive raycasts using Normalized Device Coordinates (NDC) with the Y-axis correctly negated:
  ```typescript
  mouse.x = (clientX / width) * 2 - 1;
  mouse.y = -(clientY / height) * 2 + 1;
  ```
