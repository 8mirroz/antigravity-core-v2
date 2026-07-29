# Lottie Agent Toolkit Integration Report

Agent OS root: `/Users/user/antigravity-core`
Toolkit root: `repos/packages/lottie-agent-toolkit`
Projects integrated: none — the discovery found no selected application with
existing Lottie usage; infrastructure packages were deliberately not given a
runtime dependency.
Packages installed: `@lottiefiles/dotlottie-io@0.0.4`,
`@lottiefiles/relottie@1.16.0`, `@lottiefiles/relottie-cli@1.16.0`,
`@lottiefiles/relottie-extract-features@1.16.0`, and
`@lottiefiles/relottie-metadata@1.16.0` as toolkit dev dependencies.
Deprecated packages found: none; no new code uses
`@lottiefiles/lottie-player`.
Configs added: `configs/tooling/lottie-tools.yaml` and
`configs/policies/lottie-policy.yaml`.
Skills added: canonical `configs/skills/lottie-pipeline` and matching
`.agent/skills/lottie-pipeline` mirror.
Validation results: toolkit doctor passed; JSON and dotLottie fixtures passed
individual validation and tree validation; controlled-write tests, registry YAML
and skill mirror hash passed.
Render smoke: not applicable — no application runtime or browser/mobile test
infrastructure was selected.
Performance measurements: fixture package size was 156 bytes JSON to 416 bytes
dotLottie; this is a format fixture, not an optimisation claim.
Unity decision: asset pipeline only; native FFI remains disabled.
Risks: Corepack 0.34 cannot activate pinned pnpm under the current Node 26
PATH. Validation used the already installed pinned pnpm binary without changing
the lockfile or project dependencies.
Rollback: remove the Lottie toolkit package, Lottie config/policy/skill files,
AGENTS inclusion, workflow, plan, and report. No project package migration is
required.
Remaining work: select a real web/mobile application before installing exactly
one runtime adapter and applying the supplied reduced-motion, offscreen-freeze,
worker threshold, URL allowlist, feature-flag, rollback, render-smoke, and
measured performance integration.
