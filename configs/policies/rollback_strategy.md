# Rollback Strategy — Antigravity Core v4.2

## Purpose
Defines procedures for rolling back failed updates, bad adaptations, and broken imports.

## Rollback Triggers
- Registry linter reports critical errors after a change
- Adapter compilation fails for any active agent
- Workflow execution fails due to missing references
- Import causes collision with canonical agents

## Rollback Levels

### Level 1: Config Rollback (Safe)
**Scope:** Single config file
**Method:** `git checkout HEAD -- <file>`
**Examples:** Broken workflow YAML, incorrect agent definition

### Level 2: Index Rollback (Safe)
**Scope:** Registry indexes
**Method:** Rebuild indexes from file system state
**Command:** `python scripts/validation/lint_registry.py --fix`
**Examples:** Stale index after agent deletion

### Level 3: Adapter Rollback (Moderate Risk)
**Scope:** Adapter templates and wrappers
**Method:** `git checkout HEAD -- configs/adapters/`
**Warning:** Loses local adapter customizations
**Recovery:** Re-create templates from canonical agent definitions

### Level 4: Import Rejection (Moderate Risk)
**Scope:** Imported agent pack
**Method:** Set `status: rejected` in `import_status.yaml` and rebuild index
**Command:** Update import_status.yaml → rebuild agents.index.yaml
**Warning:** All imported agents become unavailable immediately

### Level 5: Full Registry Rollback (High Risk)
**Scope:** Entire configs/registry/ directory
**Method:** `git checkout HEAD -- configs/registry/`
**Warning:** Loses ALL local registry changes
**Recovery:** Re-apply local changes from git history

## Pre-Rollback Checklist
- [ ] Document the failure (what broke, when, by what change)
- [ ] Identify rollback level required
- [ ] Backup current state: `git stash push -m "pre-rollback-$(date +%Y%m%d)"`
- [ ] Verify rollback target exists: `git log --oneline configs/registry/ | head -5`

## Post-Rollback Checklist
- [ ] Re-run registry linter: `python scripts/validation/lint_registry.py`
- [ ] Rebuild indexes
- [ ] Verify active workflows reference existing agents
- [ ] Verify adapter templates exist for mapped agents
- [ ] Run quality checks: `make quality`

## Versioning
All rollback events should be logged in: `audit/rollback_log.md`
Format: `YYYY-MM-DD | level | reason | files_affected | outcome`
