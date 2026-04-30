# 07 — Reference Regression Report

**Date**: 2026-04-29
**Auditor**: Senior Agentic Systems QA Architect

## Scan Methodology
- **Scope**: Entire repository excluding `.git`, `node_modules`, `venv`.
- **Targets**: Old paths (`repos/repos`, `docs/AntiQ v3`), old scripts (`ag-auto` in root), and root agent files.

## Regression Matrix

| Pattern | Status | Classification | Notes |
|---------|--------|----------------|-------|
| `repos/repos` | ✅ CLEARED | N/A | No active references found. |
| `AntiQ v3` | ✅ CLEANED | **EXPECTED** | References in `migration/` and within files in `docs/antiq-v3/` are intentional (product name). |
| `docs/AntiQ v3` | ✅ REMOVED | N/A | All path-based references updated to `docs/antiq-v3`. |
| `ag-auto` | ✅ UPDATED | **SHIM-COMPATIBLE** | Root calls resolved to `scripts/ag-auto`. |
| `AGENTS.md` | ✅ PRESERVED | **SHIM-COMPATIBLE** | Root file is a shim; canonical version is in `configs/agents/`. |
| `RULES.md` | ✅ PRESERVED | **SHIM-COMPATIBLE** | Root file is a shim; canonical version is in `configs/agents/`. |
| `CLAUDE.md` | ✅ PRESERVED | **SHIM-COMPATIBLE** | Root file is a shim; canonical version is in `configs/agents/`. |
| `outputs` | ✅ UPDATED | **EXPECTED** | Symlink in root remains for transient redirection. |
| `sandbox/runtime`| ✅ CLEANED | **EXPECTED** | References to the directory remain; content was purged. |

## Detailed Findings

### Expected References
- **Audit Trails**: Files in `migration/` contain history of the old paths.
- **Submodules**: `repos/workflows/Antigravity-Workflow-System` contains historical PRDs referencing `AGENTS.md`. These are considered immutable context and are compatible with the current shim-based discovery.

### Blockers
- **NONE**: No broken references or unknown path dependencies detected.

## Conclusion
The repository has been successfully normalized. All active workflows and tools are using the updated path structure.
