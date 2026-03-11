# AntiQ v3 Product Specification (MVP)

## 1. Product Intent
AntiQ v3 is an internal-first audit framework for AI teams that need deterministic UX/UI quality assessments with reusable outputs.

The MVP objective is to standardize how teams run UX audits across three profiles (`saas`, `ecommerce`, `luxury`) and consume consistent artifacts in downstream workflows.

## 2. Target Audience
Primary users:
1. AI architects defining audit standards.
2. Prompt/workflow engineers integrating audits into delivery pipelines.
3. Product/design reviewers consuming structured findings.

## 3. Problem Statement
Current audit knowledge is fragmented across prompts and archived notes. Teams lack:
1. A single canonical audit contract.
2. Deterministic output behavior.
3. Routing-aligned telemetry for operational trust.
4. Reusable integration points for new projects.

## 4. Scope
In scope:
1. Unified request/result contracts.
2. Deterministic audit output structure.
3. Support for `saas`, `ecommerce`, `luxury`.
4. Integration via workflow + skill + templates.
5. Canonical documentation in `docs/AntiQ v3/specs`.

Out of scope:
1. External SaaS productization.
2. Deep runtime router refactoring.
3. Full CI/CD rollout across all repositories.

## 5. Core Use Cases
1. Run audit for a project and obtain `result.json` plus `report.md`.
2. Compare repeated runs and confirm determinism with stable hash.
3. Reuse same contract in a new project without rewriting schemas.
4. Trace routing source to canonical v4 orchestrator config.

## 6. Functional Requirements
1. Input must validate against `audit-request.schema.json`.
2. Output must validate against `audit-result.schema.json`.
3. Supported profile enum is fixed: `saas | ecommerce | luxury`.
4. Finding severity enum is fixed: `P0 | P1 | P2 | P3`.
5. Every finding must include actionable and testable fields.
6. Output telemetry must expose routing and cost/time metadata.
7. Output determinism section must contain hash and normalization rules.
8. Artifacts must follow:
`logs/antiq-v3/runs/<run_id>/result.json`
`logs/antiq-v3/runs/<run_id>/report.md`

## 7. Non-Functional Requirements
1. Determinism first: identical input should yield identical normalized hash.
2. Contract clarity: all public fields documented and schema-bound.
3. Audit readability: markdown report must mirror structured JSON.
4. Integration safety: canonical routing sources only (`configs/orchestrator/*`).

## 8. Success Criteria (MVP)
1. Three profile requests validate against request schema.
2. At least one representative result validates against result schema.
3. Determinism check passes for repeated normalization/hash runs.
4. Documentation index resolves all core spec and contract links.
5. Workflow and skill references are sufficient for new-project bootstrap.

## 9. Definition of Done
The MVP is complete when:
1. Three specification documents are published.
2. Contracts and examples are published.
3. Workflow, skill, and templates are published.
4. Acceptance scenarios are executed and pass.
5. Index entrypoint is published in `docs/plans`.

## 10. Risks and Mitigations
1. Risk: Profile drift across prompts.
Mitigation: profile config schema and fixed profile references.
2. Risk: Non-deterministic report formatting.
Mitigation: normalization rules plus stable key ordering.
3. Risk: Legacy routing confusion.
Mitigation: explicit source-of-truth matrix and historical archive policy.
