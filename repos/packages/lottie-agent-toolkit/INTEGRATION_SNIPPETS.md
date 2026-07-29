# Integration snippets

## Hermes capability registry

Добавьте импорт `configs/lottie-tools.yaml` в общий registry. Рекомендуемая классификация:

```yaml
tool_groups:
  lottie_read:
    capabilities:
      - lottie.doctor
      - lottie.inspect
      - lottie.validate
      - lottie.validate_tree

  lottie_write:
    approval: bounded
    capabilities:
      - lottie.normalize
      - lottie.pack

  lottie_native:
    approval: explicit
    disabled_by_default: true
    capabilities:
      - lottie.native_ffi_build
```

## Codex project config

```toml
# .codex/config.toml
[env]
LOTTIE_TOOLKIT_ROOT = "/Users/user/antigravity-core/repos/packages/lottie-agent-toolkit"
LOTTIE_WORKSPACE_ROOT = "/absolute/path/to/project"

[profiles.lottie_review]
approval_policy = "on-request"
sandbox_mode = "workspace-write"
```

## Root AGENTS.md

```md
## Lottie workflow

When a task touches `.json` Lottie or `.lottie` files:

1. Read `AGENTS.lottie.md`.
2. Load `skills/lottie-pipeline/SKILL.md`.
3. Run inspect and validate before editing.
4. Keep source immutable.
5. Select only one platform runtime.
6. Require render smoke test and budget report.
7. Treat Unity native FFI as approval-gated.
```

## Project package installation

```bash
# Vanilla / framework-agnostic canvas
pnpm add @lottiefiles/dotlottie-web

# React / Next.js
pnpm add @lottiefiles/dotlottie-react

# Vue
pnpm add @lottiefiles/dotlottie-vue

# Svelte
pnpm add @lottiefiles/dotlottie-svelte

# Solid
pnpm add @lottiefiles/dotlottie-solid

# Web Component
pnpm add @lottiefiles/dotlottie-wc

# React Native
pnpm add @lottiefiles/dotlottie-react-native
```

Устанавливайте только одну строку, соответствующую реальному target framework.
Worker подключается только после замера конкуренции или сложности, а не по
наличию `OffscreenCanvas`.

## Project scripts

```json
{
  "scripts": {
    "lottie:inspect": "pnpm --dir \"$LOTTIE_TOOLKIT_ROOT\" run lottie:inspect --",
    "lottie:validate": "pnpm --dir \"$LOTTIE_TOOLKIT_ROOT\" run lottie:validate --",
    "lottie:validate-tree": "pnpm --dir \"$LOTTIE_TOOLKIT_ROOT\" run lottie:validate-tree -- assets/lottie",
    "lottie:normalize": "LOTTIE_WORKSPACE_ROOT=\"$PWD\" pnpm --dir \"$LOTTIE_TOOLKIT_ROOT\" run lottie:normalize --",
    "lottie:pack": "LOTTIE_WORKSPACE_ROOT=\"$PWD\" pnpm --dir \"$LOTTIE_TOOLKIT_ROOT\" run lottie:pack --"
  }
}
```
