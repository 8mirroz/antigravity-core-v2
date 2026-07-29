# Migration guide

## Deprecated web component

Replace:

```text
@lottiefiles/lottie-player
```

with:

```text
@lottiefiles/dotlottie-wc
```

Do not perform a blind tag rename. Verify:

- event names;
- access to the underlying player instance;
- autoplay and loop behavior;
- SSR/client-only loading;
- `.json` and `.lottie` sources;
- CSP and WASM loading;
- reduced-motion behavior.

## Legacy JSON-only delivery

Migration sequence:

1. Validate the original JSON.
2. Package it into a new `.lottie`.
3. Compare file sizes.
4. Render the same representative frames in the target runtime.
5. Check fonts/images/audio.
6. Check markers, themes, slots and state machines.
7. Switch behind a feature flag.
8. Retain JSON rollback for one release.

## React Native

- Add `.lottie` to Metro assets.
- iOS requires native pods and the project deployment target supported by the selected package version.
- Expo Go does not include the native module; use a development build or an explicit web fallback.
- Test Paper and Fabric separately if the project supports both.

## Native mobile

Do not clone player repositories into the app as source unless contributing to the player. Use the platform package manager and pin the resolved dependency.

## Custom native / Unity

Create a separate ADR before using `dotlottie-rs` C API. The ADR must define:

- supported platforms and architectures;
- renderer backend;
- memory ownership;
- render-thread ownership;
- asset loading;
- error propagation;
- lifecycle and domain reload behavior;
- build artifacts;
- CI matrix;
- rollback.
