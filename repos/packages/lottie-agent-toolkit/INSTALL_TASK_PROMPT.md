# Master task for Codex / Hermes

## Objective

Install and integrate the Lottie Agent Toolkit into the governed Agent OS and selected projects. Do not blindly install every LottieFiles repository.

## Environment assumptions

- macOS, Apple Silicon.
- Codex and Hermes are available.
- Main instructions are in `AGENTS.md` / `GEMINI.md`.
- Secrets and `.env` must not be read.
- No `sudo`.
- No `curl | bash`.
- No destructive deletion.
- All writes stay inside the approved workspace.
- Native FFI and Unity plugins require explicit approval.

## Execution phases

### Phase 0 — Discovery

1. Locate the canonical Agent OS root.
2. Read `AGENTS.md`, `GEMINI.md`, manifests, permissions and tool registry.
3. Detect Node, Corepack, pnpm, Rust, Xcode, Android SDK and Unity without changing them.
4. Inventory existing Lottie/dotLottie packages and deprecated `@lottiefiles/lottie-player` usage.
5. Produce a change plan before writes.

### Phase 1 — Shared toolkit

1. Copy this toolkit to the approved shared tools location.
2. Run `scripts/install_lottie_toolkit.sh`.
3. Verify lockfile creation.
4. Run `pnpm run doctor`.
5. Run validator against at least one known-good JSON and one `.lottie` fixture if available.
6. Do not clone or build `dotlottie-rs`.

### Phase 2 — Agent integration

1. Install `skills/lottie-pipeline/` into the skills registry.
2. Register `configs/lottie-tools.yaml`.
3. Register `configs/lottie-policy.yaml`.
4. Include `AGENTS.lottie.md` from the canonical root instructions.
5. Map risks:
   - inspect/validate = SAFE_READ_ONLY;
   - normalize/pack = CONTROLLED_WRITE;
   - native FFI = DANGEROUS and disabled.
6. Add timeouts and workspace boundaries.

### Phase 3 — Project routing

For each selected project:

1. Detect target framework/platform.
2. Install exactly one runtime package.
3. Add project scripts pointing to the shared toolkit.
4. Add reduced-motion handling.
5. Add WASM preload strategy for critical web motion.
6. Add worker usage only when complexity or concurrency justifies it.
7. Add state-machine URL allowlist.
8. Add feature flag and rollback where migrating existing players.

### Phase 4 — Unity

1. Do not install a native Unity Lottie runtime automatically.
2. Classify each use case:
   - WebGL overlay;
   - pre-rendered game asset;
   - custom native FFI.
3. Use the first two paths by default.
4. For FFI, create only an ADR and implementation plan; do not build without approval.

### Phase 5 — CI and validation

1. Add `.github/workflows/lottie-quality.yml`.
2. Ensure the workflow only runs on relevant paths.
3. Validate all `.json` and `.lottie` assets.
4. Add render smoke tests where the project already has browser or mobile test infrastructure.
5. Report size before/after and warnings.
6. Do not claim optimization without measured evidence.

## Acceptance criteria

- Shared toolkit doctor passes.
- Tool registry is valid.
- No global package installation.
- No deprecated player in new code.
- Only target-specific runtime packages are installed.
- Source animations remain unchanged.
- CI validates the asset tree.
- Reduced-motion behavior exists.
- State-machine URL actions are allowlisted.
- Unity native FFI remains disabled unless explicitly approved.
- Final report lists commands, changed files, versions, tests, risks and rollback.

## Final report template

```text
Agent OS root:
Toolkit root:
Projects integrated:
Packages installed:
Deprecated packages found:
Configs added:
Skills added:
Validation results:
Render smoke:
Performance measurements:
Unity decision:
Risks:
Rollback:
Remaining work:
```
