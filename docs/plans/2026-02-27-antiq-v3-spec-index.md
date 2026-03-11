# AntiQ v3 MVP Spec Index

This index is the planning entrypoint for the AntiQ v3 MVP package.

## Core Specifications
1. [Product Spec](../AntiQ v3/specs/01-product-spec.md)
2. [System Architecture](../AntiQ v3/specs/02-system-architecture.md)
3. [Docs Restructuring](../AntiQ v3/specs/03-docs-restructuring.md)

## Contracts
1. [AuditRequest Schema](../AntiQ v3/specs/contracts/audit-request.schema.json)
2. [AuditResult Schema](../AntiQ v3/specs/contracts/audit-result.schema.json)
3. [ProfileConfig Schema](../AntiQ v3/specs/contracts/profile-config.schema.json)

## Examples
1. [SaaS Request](../AntiQ v3/specs/examples/saas.request.json)
2. [E-commerce Request](../AntiQ v3/specs/examples/ecommerce.request.json)
3. [Luxury Request](../AntiQ v3/specs/examples/luxury.request.json)
4. [Sample Result](../AntiQ v3/specs/examples/sample.result.json)
5. [Sample Report](../AntiQ v3/specs/examples/sample.report.md)

## Integration Assets
1. [Workflow: antiq-v3-audit](../../repos/workflows/Antigravity-Workflow-System/.agent/workflows/antiq-v3-audit.md)
2. [Skill: antiq-v3-audit](../../.agent/skills/antiq-v3-audit/SKILL.md)
3. [Template: report](../../templates/design/antiq-v3/report-template.md)
4. [Template: result](../../templates/design/antiq-v3/result-template.json)

## Acceptance Gates
1. Request/Result schema validation must pass.
2. Determinism hash must be stable across repeated runs.
3. Routing source must align with canonical v4 orchestrator docs.
4. Report content must be consistent with `sample.result.json`.
