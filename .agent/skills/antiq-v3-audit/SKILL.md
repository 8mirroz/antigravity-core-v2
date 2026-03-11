---
name: antiq-v3-audit
description: Deterministic AntiQ v3 UX/UI audit skill for internal teams with schema-bound outputs.
---

# AntiQ v3 Audit Skill

## Scope
Use this skill when running profile-based UX/UI audits with deterministic and reusable outputs.

## Supported Profiles
1. `saas`
2. `ecommerce`
3. `luxury`

## Canonical Contracts
1. `docs/AntiQ v3/specs/contracts/audit-request.schema.json`
2. `docs/AntiQ v3/specs/contracts/audit-result.schema.json`
3. `docs/AntiQ v3/specs/contracts/profile-config.schema.json`

## Execution Baseline
1. Validate request schema.
2. Apply profile reference checklist.
3. Align routing context with `configs/orchestrator/router.yaml` and `configs/orchestrator/models.yaml`.
4. Emit JSON result + markdown report.
5. Validate result schema and determinism hash.

## Profile References
1. `references/saas.md`
2. `references/ecommerce.md`
3. `references/luxury.md`

## Output Convention
- `logs/antiq-v3/runs/<run_id>/result.json`
- `logs/antiq-v3/runs/<run_id>/report.md`

## Quality Gate
Required before handoff:
1. Schema validation passes.
2. Determinism hash is stable.
3. Report mirrors result payload.
