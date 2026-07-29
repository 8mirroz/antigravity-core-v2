# Lottie Agent Toolkit Integration Plan

## Scope

Install the supplied toolkit as a shared Agent OS package, register its governed
capabilities, publish its skill, and add a path-scoped quality gate. The
repository contains no Lottie assets, deprecated players, or selected
application runtime to migrate, so no project runtime package is installed.

## Plan

1. Place the toolkit in `repos/packages/lottie-agent-toolkit` and create
   deterministic JSON and dotLottie validation fixtures.
2. Register the toolkit's commands and policy under the canonical
   `configs/tooling` and `configs/policies` directories; disable native FFI.
3. Install the Lottie skill through `configs/skills/ACTIVE_SKILLS.md` and
   publish a matching `.agent/skills` mirror without altering unrelated skills.
4. Extend the canonical agent instructions and add a root GitHub Actions quality
   gate scoped to toolkit, policy, skill, and Lottie asset paths.
5. Run the toolkit installer, doctor, JSON/dotLottie validation, config syntax
   checks, skill-registry verification, and relevant repository checks.

## Boundaries

- No secrets or `.env` files are read.
- No global package install, `sudo`, `curl | bash`, native FFI, or
  `dotlottie-rs` build is performed.
- Existing source animations are not modified.
- Project routing remains deferred until an application target is selected.
