# AntiQ v3 Documentation Restructuring (MVP)

## 1. Objective
Create a canonical and reusable documentation structure for AntiQ v3 that integrates with current Antigravity planning and execution flows.

## 2. Canonical Information Architecture
Primary canonical tree:
1. `docs/antiq-v3/specs/01-product-spec.md`
2. `docs/antiq-v3/specs/02-system-architecture.md`
3. `docs/antiq-v3/specs/03-docs-restructuring.md`
4. `docs/antiq-v3/specs/contracts/*`
5. `docs/antiq-v3/specs/examples/*`

Planning entrypoint:
- `docs/plans/2026-02-27-antiq-v3-spec-index.md`

## 3. Source-of-Truth Matrix
1. Audit contracts:
- Canonical: `docs/antiq-v3/specs/contracts/*.schema.json`
- Non-canonical: any ad-hoc JSON examples outside `specs/examples`.

2. Routing alignment:
- Canonical: `configs/orchestrator/router.yaml`, `configs/orchestrator/models.yaml`
- Legacy compatibility only: old routing references in historical docs.

3. Audit profile references:
- Canonical: `.agent/skills/antiq-v3-audit/references/*.md`
- Supporting context: `docs/antiq-v3/ux_audit_prompts/*`.

## 4. Archive Policy for Existing Materials
All documents under `docs/antiq-v3/*_archive` are marked as:
- Status: `historical/reference`
- Role: background context, not implementation authority.

This policy avoids source drift and prevents accidental use of legacy constraints as canonical requirements.

## 5. Navigation and Discoverability
1. All AntiQ v3 entries start from `docs/plans/2026-02-27-antiq-v3-spec-index.md`.
2. The index links to product, architecture, restructuring, contracts, and examples.
3. The skill/workflow/template paths are listed in the index for implementation handoff.

## 6. Reuse Bootstrap for New Projects
Bootstrap sequence:
1. Copy or adapt `audit-request` example for selected profile.
2. Validate request against `audit-request.schema.json`.
3. Execute AntiQ workflow contract.
4. Store `result.json` and `report.md` using artifact convention.
5. Verify determinism and routing-alignment gates.

Minimal reusable assets:
1. `.agent/workflows/antiq-v3-audit.md`
2. `.agent/skills/antiq-v3-audit/SKILL.md`
3. `templates/design/antiq-v3/*`
4. `docs/antiq-v3/specs/contracts/*`

## 7. Governance Rules
1. New AntiQ v3 content is English-only for interoperability.
2. Contract changes require explicit schema version update.
3. Acceptance checks must pass before marking updates complete.
4. Index links must remain valid after each update.
