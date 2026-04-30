# 09 — Governance Lock

**Date**: 2026-04-29
**Auditor**: Senior Agentic Systems QA Architect

## Overview
The repository has been locked under a new governance policy to prevent future hygiene drift. This policy codifies the structural improvements made during Migration v1.

## Locked Components

### 1. Root Hygiene
- **Shim Enforcement**: All core agent instructions in the root MUST remain as shims pointing to `configs/agents/`.
- **Allowed Files**: Only high-level project metadata and configuration entry points are permitted in the root.

### 2. Path Integrity
- **Docs**: New documentation MUST follow the `kebab-case` naming convention.
- **Scripts**: All executable scripts MUST reside in `scripts/` or designated package-level `scripts/` folders. Placement within `docs/` is prohibited.

### 3. Artifact Policy
- **Isolation**: Transient runtime data is strictly isolated to `sandbox/runtime/`.
- **Audit Trails**: Migrations must produce durable evidence in `migration/`.

## Policy Document
The canonical policy is available at: [**configs/governance/repository_policy.yaml**](file:///Users/user/antigravity-core/configs/governance/repository_policy.yaml)

## Enforcement Mechanism
- **Validation**: `swarmctl doctor` and `test-smoke` are now the mandatory quality gates for any structural change.
- **Future Audits**: Any deviation from the `allowed_files` list should be flagged as a hygiene violation.
