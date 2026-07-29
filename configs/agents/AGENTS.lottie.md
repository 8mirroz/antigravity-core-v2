# Lottie / dotLottie Agent Rules

These rules apply to Lottie JSON, `.lottie`, motion UI, player integration,
optimisation, and conversion tasks.

## Required routing

1. Identify the target platform and framework before choosing a runtime.
2. Install exactly one target-specific runtime package in an application; never
   install every LottieFiles runtime.
3. Inspect and validate the input before modification, retain the source, and
   write transformed output to a new file.
4. Run a render smoke test, record byte size before and after, and implement
   reduced-motion behaviour.

Use `configs/skills/lottie-pipeline/SKILL.md` for the detailed workflow and
`configs/tooling/lottie-tools.yaml` plus `configs/policies/lottie-policy.yaml`
as the capability and safety sources of truth.

## Security and Unity boundary

- State-machine URL actions require a user gesture and the explicit host
  allowlist in the Lottie policy; unknown protocols and wildcard hosts are
  rejected.
- Never read secrets or `.env` files, use global package installation,
  `sudo`, or `curl | bash`.
- Unity defaults to a WebGL overlay or pre-rendered asset pipeline. Native FFI
  and `dotlottie-rs` are disabled pending a separate approved ADR and
  platform build matrix.
