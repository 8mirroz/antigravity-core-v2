---
name: lottie-pipeline
description: Inspect, validate, package, integrate and optimize Lottie JSON and dotLottie files for web, mobile and governed Unity asset pipelines.
license: MIT
version: 1.0.0
---

# Lottie Pipeline Skill

Use this skill when a task mentions Lottie, dotLottie, `.lottie`, Bodymovin JSON, UI motion, animation player integration, state machines, themes, slots, conversion, file-size reduction or cross-platform playback.

## Decision sequence

1. Identify the target platform and framework.
2. Identify whether the input is `.json` or `.lottie`.
3. Inspect metadata and feature usage.
4. Validate structure and budgets before modification.
5. Select exactly one runtime adapter.
6. Prefer `.lottie` for production delivery unless compatibility requires JSON.
7. Apply only reversible transformations.
8. Render-test the result on the target runtime.
9. Compare performance and visual output.
10. Report changes and rollback path.

## Package selection

- Direct web canvas / maximum control: `@lottiefiles/dotlottie-web`.
- React / Next.js: `@lottiefiles/dotlottie-react`.
- Vue/Svelte/Solid: first-party framework package.
- No framework: `@lottiefiles/dotlottie-wc`.
- React Native: `@lottiefiles/dotlottie-react-native`.
- iOS: `dotlottie-ios`.
- Android: `dotlottie-android`.
- Build/read/modify `.lottie`: `@lottiefiles/dotlottie-io`.
- AST inspection/transformation: relottie.
- Native custom runtime: `dotlottie-rs`, isolated and approval-gated.

## Web implementation defaults

- Preload the WASM engine before the first critical animation.
- Use workers when multiple or complex animations compete with application JS.
- Keep a software renderer fallback.
- Freeze animations outside viewport.
- Respect reduced-motion preferences.
- Use explicit width/height or aspect-ratio to avoid layout shift.
- Do not use CDN `latest` in production.
- Keep package and WASM preload versions identical.

## State machine security

- Require a real user gesture before URL actions.
- Use an explicit allowlist.
- Reject unknown protocols and wildcard hosts.
- Log state-machine errors and transitions during QA.
- Do not treat animation files as trusted executable content.

## Unity routing

Unity does not receive a native player automatically from this toolkit.

Default choices:

1. WebGL/HTML UI: use `dotlottie-web`.
2. Native UI where vector runtime is unnecessary: pre-render to an approved game asset.
3. Custom native FFI: separate C/C++ plugin project, platform matrix, memory ownership contract, render-thread rules and automated builds.

## Transformation policy

Safe by default:

- whitespace minification;
- packaging JSON into `.lottie`;
- manifest inspection;
- metadata and feature extraction;
- deterministic copy to a new output;
- explicit asset embedding.

Approval required:

- path simplification;
- keyframe reduction;
- layer removal;
- expression removal;
- font substitution;
- image recompression;
- state-machine edits;
- theme/slot rewrites.

## Completion criteria

- Valid input and output.
- Target runtime installed only where needed.
- Smoke test passes.
- Size and performance measured.
- Reduced-motion behavior exists.
- Security policy applied to state machines.
- Source file retained.
- Report contains rollback instructions.
