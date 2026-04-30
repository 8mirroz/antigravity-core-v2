# Repository Hygiene Migration v1 — Dry-Run Report

## Summary of Operations
The non-destructive phase of the migration has been completed successfully. All critical agent instructions have been consolidated, documentation paths normalized, and temporary files quarantined.

### 1. Agent Instruction Consolidation
- **Canonical Files Created**:
  - `configs/agents/AGENTS.md`
  - `configs/agents/RULES.md`
  - `configs/agents/CLAUDE.md`
  - `configs/agents/QWEN.md`
- **Compatibility Shims Installed**:
  - Root `AGENTS.md`, `RULES.md`, `CLAUDE.md`, `QWEN.md` now act as redirection pointers.

### 2. Documentation Normalization
- **Renamed**: `docs/AntiQ v3` -> `docs/antiq-v3`
- **Reference Updates**: ~90+ occurrences of the old path were updated across the codebase (tests, src, docs, templates).
- **Verification**: `grep` confirmed `docs/antiq-v3` is now correctly referenced in `test_eggent_design_guard.py`.

### 3. Temporary File Quarantine
- **Moved to `migration/quarantine/`**:
  - `scratch/*`
  - `output/*`
  - `sandbox/runtime/*` (Traces, benchmarks, reliability reports)
- **Moved to `scripts/`**:
  - `ag-auto` (Path corrected to `../repos/packages/agent-os/scripts/ag-auto`)

### 4. System Health Check
- **Tool**: `swarmctl.py doctor`
- **Result**: System logic remains intact. 
- **Note**: Some pre-existing governance failures were detected (missing `EXECUTION_TRUTH_CONTRACT.md` etc.), which are unrelated to this migration but documented in the logs.

## Next Steps: Phase 4 (Destructive Cleanup)
The following items are scheduled for removal:
1. `repos/repos/` (Confirmed redundant nested duplicate)
2. `policy/` (Empty directory)
3. `migration/quarantine/` (Old traces and temporary files)

---
**Status**: Ready for final approval of Phase 4.
