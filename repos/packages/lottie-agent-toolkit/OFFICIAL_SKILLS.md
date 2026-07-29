# Official agent skills

## Recommended two-skill model

Use two independent layers:

1. `lottie-pipeline` — technical routing, inspection, validation, packaging, security and runtime integration.
2. `motion-design` — timing, easing, choreography, emotional intent and motion quality.

This avoids mixing implementation/tool permissions with creative motion direction.

## LottieFiles/motion-design-skill

The official repository is designed for AI agents and includes:

- a core `SKILL.md`;
- decision frameworks;
- motion personality;
- UI-adapted animation principles;
- entrance/exit and state-feedback patterns;
- timing/easing reference;
- quality and troubleshooting checklists.

Recommended installation policy:

1. Review the repository and license.
2. Pin a reviewed commit.
3. Copy `skills/motion-design/` into the governed skill registry.
4. Record source repository and commit in the Agent OS manifest.
5. Do not auto-update on every agent run.

Example manifest:

```yaml
skills:
  motion-design:
    source: LottieFiles/motion-design-skill
    commit: "<reviewed-full-commit-sha>"
    license: MIT
    update_policy: manual_review
    risk: SAFE_INSTRUCTION_ONLY
```

## LottieFiles/dotlottie-web/SKILL.md

The `dotlottie-web` repository also publishes an implementation skill focused on web/React usage, workers, state machines, theming, slots and performance.

Use it as an upstream reference or a pinned supplementary skill. The local `lottie-pipeline` skill remains authoritative for:

- Agent OS permissions;
- source immutability;
- shared CLI routing;
- Unity restrictions;
- state-machine URL policy;
- CI gates;
- rollback and reporting.

## Update workflow

```text
CHECK_UPSTREAM
  → REVIEW_DIFF
  → VERIFY_LICENSE
  → UPDATE_PIN
  → RUN SKILL REGRESSION PROMPTS
  → MERGE
```

Never let an agent silently replace a reviewed skill with the current upstream `main`.
