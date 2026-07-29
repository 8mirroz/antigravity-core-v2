# Unity integration policy

## Supported default path

Lottie is treated as a source asset, not as an automatically trusted Unity runtime dependency.

### Path A — WebGL/HTML overlay

Use `@lottiefiles/dotlottie-web` in the web shell. Keep communication with Unity through a narrow message bridge.

### Path B — Native Unity asset

Convert through an approved content pipeline to:

- sprite sheet;
- transparent video;
- static fallback;
- Unity animation/particle asset where semantic conversion is practical.

The conversion output must be reviewed visually and checked for memory, import settings and platform compression.

### Path C — Custom `dotlottie-rs` native plugin

Disabled by default.

Required before implementation:

1. ADR.
2. C ABI wrapper.
3. Per-platform binaries.
4. Unity lifecycle and domain reload handling.
5. RenderTexture or texture upload strategy.
6. Main/render thread contract.
7. Memory ownership tests.
8. iOS/Android/macOS/Windows CI.
9. PlayMode smoke scene.
10. Fallback asset and removal plan.

Do not make Path C part of the core Unity template until it passes all gates.
