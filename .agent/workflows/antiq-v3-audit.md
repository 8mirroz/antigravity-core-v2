---
description: Детерминированный UX/UI аудит для AntiQ v3 (SaaS, e-commerce, luxury) с использованием схем и выравниванием маршрутизации.
---

# /antiq-v3-audit

## Purpose
Run a deterministic audit and return:
1. `result.json` matching `AuditResult` schema.
2. `report.md` synchronized with the JSON payload.

## Input Contract
Use `docs/AntiQ v3/specs/contracts/audit-request.schema.json`.

Required fields:
- `version`
- `project_id`
- `profile`
- `input`
- `constraints`
- `routing_context`
- `metadata`

## Output Contract
Use `docs/AntiQ v3/specs/contracts/audit-result.schema.json`.

Required outputs:
- `logs/antiq-v3/runs/<run_id>/result.json`
- `logs/antiq-v3/runs/<run_id>/report.md`

## Execution Steps
1. Validate request payload against request schema.
2. Resolve profile reference:
- `saas` -> `.agent/skills/antiq-v3-audit/references/saas.md`
- `ecommerce` -> `.agent/skills/antiq-v3-audit/references/ecommerce.md`
- `luxury` -> `.agent/skills/antiq-v3-audit/references/luxury.md`
3. Enforce routing alignment with canonical v4 files:
- `configs/orchestrator/router.yaml`
- `configs/orchestrator/models.yaml`
4. Produce structured scorecard, findings, and recommendations.
5. Normalize payload and compute deterministic hash.
6. Validate output schema.
7. Build markdown report from report template.
8. Store artifacts using standard run path convention.

## Required Validation Gates
1. Request schema pass.
2. Result schema pass.
3. Determinism hash stability for repeated normalization.
4. Report and JSON consistency.
5. Routing source recorded as canonical v4 source.

## Constraints
1. Do not use legacy routing docs as canonical source.
2. Do not emit non-enum severity/profile values.
3. Do not publish result/report if schema validation fails.
