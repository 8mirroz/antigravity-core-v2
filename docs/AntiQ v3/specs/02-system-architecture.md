# AntiQ v3 System Architecture (MVP)

## 1. Architecture Goal
Provide a deterministic, schema-first audit pipeline that produces machine-readable and human-readable outputs for internal AI operations.

## 2. Component Model
1. Request Ingestion
Accepts `AuditRequest` payload.
2. Profile Resolver
Loads profile behavior for `saas`, `ecommerce`, `luxury`.
3. Routing Aligner
Pins routing context to canonical sources:
- `configs/orchestrator/router.yaml`
- `configs/orchestrator/models.yaml`
4. Audit Executor
Generates scores, findings, recommendations, execution metadata.
5. Normalization Engine
Sorts deterministic fields and computes `determinism_hash`.
6. Validation Layer
Runs schema validation, determinism checks, and routing source checks.
7. Report Assembler
Builds markdown report synchronized with JSON result.
8. Artifact Publisher
Writes outputs under `logs/antiq-v3/runs/<run_id>/`.

## 3. Public Contracts
## 3.1 AuditRequest
Required root fields:
- `version`
- `project_id`
- `profile`
- `input`
- `constraints`
- `routing_context`
- `metadata`

## 3.2 AuditResult
Required root fields:
- `run_id`
- `request_fingerprint`
- `profile`
- `scores`
- `findings`
- `recommendations`
- `execution`
- `determinism`
- `artifacts`

## 3.3 Key Enums
- `profile`: `saas | ecommerce | luxury`
- `severity`: `P0 | P1 | P2 | P3`

## 4. Data Flow
1. Validate incoming payload against `audit-request.schema.json`.
2. Resolve profile configuration and attach audit dimensions.
3. Resolve routing context from canonical v4 files.
4. Execute audit and collect structured findings.
5. Normalize output (stable array ordering + key ordering).
6. Compute deterministic hash over normalized payload.
7. Validate output against `audit-result.schema.json`.
8. Assemble report from result payload and template.
9. Publish JSON and markdown artifacts.

## 5. Determinism Rules
Normalization baseline:
1. Findings sorted by `severity`, then `id`.
2. Recommendations sorted by priority and identifier.
3. Numeric scores fixed to one decimal precision.
4. JSON canonicalization with sorted keys and UTF-8 encoding.
5. Hash algorithm: SHA-256 over canonical JSON bytes.

## 6. Failure Modes and Handling
1. Invalid request schema.
- Stop execution.
- Return validation errors with paths.
2. Unknown profile.
- Stop execution.
- Return enum constraint error.
3. Missing routing source.
- Mark run invalid for acceptance.
- Return routing alignment error.
4. Report mismatch with JSON.
- Fail consistency check.
- Regenerate report from canonical result.

## 7. Validation Gates
Mandatory MVP gates:
1. Request schema pass.
2. Result schema pass.
3. Determinism hash stable across repeated runs.
4. Routing source references canonical v4 orchestrator files.
5. Findings contain complete actionability fields.

## 8. Integration Surfaces
1. Workflow: `.agent/workflows/antiq-v3-audit.md`
2. Skill: `.agent/skills/antiq-v3-audit/SKILL.md`
3. Templates:
- `templates/design/antiq-v3/report-template.md`
- `templates/design/antiq-v3/result-template.json`

## 9. Compatibility Policy
1. MVP assumes internal usage and controlled schema evolution.
2. Breaking schema changes require version bump in `version`.
3. Legacy archives remain reference-only and non-canonical.
