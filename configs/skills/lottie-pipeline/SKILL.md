---
name: lottie-pipeline
description: Inspect, validate, package, integrate and optimize Lottie JSON and dotLottie files for web, mobile and governed Unity asset pipelines.
license: MIT
version: 1.0.0
---

# Lottie Pipeline Skill

Use this skill for Lottie, dotLottie, `.lottie`, Bodymovin JSON, motion UI,
player integration, state machines, conversion, or animation performance work.

1. Identify the target platform and input type.
2. Inspect and validate before modifying an asset.
3. Select exactly one target runtime adapter.
4. Preserve the source and apply only reversible output transformations.
5. Render-test the target output, compare visual and performance evidence, and
   report size, warnings, changed files, and rollback.

Web defaults: preload the version-matched WASM engine for critical motion, use
workers only when measured complexity or concurrency justifies them, freeze
off-screen animation, and honour `prefers-reduced-motion`.

State-machine URL actions require a real user gesture and the explicit
allowlist in `configs/policies/lottie-policy.yaml`.

Unity receives no native player automatically: use a WebGL overlay or approved
pre-rendered asset. Native FFI and `dotlottie-rs` require a separate approved
ADR, platform matrix, memory and render-thread contracts, smoke tests, and
rollback plan.
