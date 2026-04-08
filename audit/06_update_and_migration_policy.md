# 06 — Update and Migration Policy

**Date:** 2026-04-08  
**Version:** 1.0.0  
**Applies to:** All future changes to Antigravity Core registry, adapters, and orchestrator.

---

## 1. Update Detection

### Manual Updates
- Changes to `configs/registry/` agents, skills, workflows
- Changes to `configs/adapters/` templates or wrappers
- Changes to `configs/orchestrator/` router, models, phases, budgets

### Automated Detection
- Run `python scripts/validation/lint_registry.py` before and after any change
- Compare `VERSION` file against current state
- Git diff of protected paths (see `configs/policies/local_override.yaml`)

### Version Bumping
Update `VERSION` file following semver:
- `MAJOR` — breaking schema/index changes, agent removals
- `MINOR` — new agents/skills/workflows, adapter additions
- `PATCH` — config fixes, typo corrections, index rebuilds

---

## 2. Migration Rules

### Schema Changes
If `configs/schemas/*.yaml` changes:
1. Create migration notes in `CHANGELOG.md`
2. Run linter against all existing entities: `python scripts/validation/lint_registry.py`
3. Fix or deprecate non-compliant entities
4. Update VERSION (MINOR or MAJOR)

### Agent Additions
1. Create agent in correct category directory
2. Validate against `agent.schema.yaml`
3. Add persona references if new personas needed
4. Update adapters if agent maps to a runtime
5. Rebuild agents index
6. Run linter to confirm no issues

### Agent Removals/Deprecations
1. Set `status: deprecated` (DO NOT delete file immediately)
2. Add `deprecated_reason` and `replacement` fields
3. Update all workflow references that use this agent
4. Rebuild indexes
5. Run linter
6. After 30 days: move file to `configs/registry/archived/`

### Skill Additions
1. Create skill YAML in correct category subdirectory
2. Validate against `skill.schema.yaml`
3. If `exec_path` declared: verify file exists
4. Update skills index
5. Map to runtime implementations in adapter skill-maps

### Workflow Changes
1. Validate all stage agent references exist
2. Validate completion criteria are present
3. Update workflows index
4. Run linter

---

## 3. Deprecation Policy

### When to Deprecate
- Agent/skill/workflow is superseded by a better alternative
- Executable path is deleted and cannot be restored
- Collision with canonical role is unresolvable
- Security or safety concern cannot be fixed otherwise

### Deprecation Steps
1. Set `status: deprecated`
2. Add `deprecated_reason` with date
3. Add `replacement` pointing to alternative
4. Set `exec_path: null` if applicable
5. Remove from active index (or mark as deprecated in index)
6. Update CHANGELOG

### After Deprecation
- Deprecated entities remain in registry for 30 days minimum
- After 30 days: move to `configs/registry/archived/`
- Keep archived for 90 days for reference
- After 90 days: safe to delete

---

## 4. Import Governance

### Before Importing External Agent Packs
1. Read `configs/policies/import_governance.yaml`
2. Create `configs/registry/agents/imported/{source}/` directory
3. Create `import_status.yaml` with:
   - Source attribution
   - Agent count
   - Initial quarantine status
   - Collision report (run linter to detect)
4. Set all imported agents to `status: quarantined`
5. Run linter to detect collisions with canonical agents
6. Document collisions in `import_status.yaml`

### Review Process
1. Review each quarantined agent for:
   - Schema compliance
   - Mission clarity (not overlapping with canonical)
   - Runtime capability fit
2. Approve or reject each agent
3. Update `import_status.yaml` with review results
4. Rebuild indexes
5. Update VERSION (MINOR)

---

## 5. Local Customization Rules

### What Can Be Modified Locally (Without Breaking Sync)
- `configs/personas/zera/` — persona customization
- `configs/adapters/*/templates/` — runtime adaptation
- `configs/adapters/*/wrappers/` — runtime binding
- `.agent/skills/` — published skill overrides
- `.agent/memory/` — local memory
- `.agent/workflows/` — local workflow variants

### What Requires PR/Review
- `configs/registry/agents/` — canonical agents
- `configs/registry/skills/` — canonical skills
- `configs/registry/workflows/` — canonical workflows
- `configs/orchestrator/router.yaml` — routing logic
- `configs/orchestrator/models.yaml` — model registry
- `configs/schemas/` — schema definitions

### Sync Procedure
1. Before pulling upstream changes: `git stash push -m "pre-sync-$(date +%Y%m%d)"`
2. Pull upstream changes
3. Run linter: `python scripts/validation/lint_registry.py`
4. Resolve any conflicts per `local_override.yaml` priority
5. Rebuild indexes
6. Run quality checks: `make quality`

---

## 6. Rollback Procedures

See `configs/policies/rollback_strategy.md` for full rollback strategy.

### Quick Rollback (Single File)
```bash
git checkout HEAD -- <file>
python scripts/validation/lint_registry.py
```

### Full Registry Rollback
```bash
git stash push -m "pre-rollback-$(date +%Y%m%d)"
git checkout HEAD -- configs/registry/
python scripts/validation/lint_registry.py
```

### Post-Rollback Validation
1. Run linter
2. Rebuild indexes if needed
3. Verify active workflow references
4. Verify adapter templates exist
5. Run quality checks

---

## 7. Decision Log

All significant architecture decisions about routing, adapters, and registry structure should be documented in:
- `docs/adr/` — for major architecture decisions
- `configs/policies/` — for policy decisions
- `audit/` — for audit findings and remediation records

### Current Decisions
| Date | Decision | Location |
|------|----------|----------|
| 2026-04-08 | Import quarantine for wshobson pack | `configs/registry/agents/imported/wshobson/import_status.yaml` |
| 2026-04-08 | Adapter templates/wrappers required for both runtimes | `configs/adapters/*/templates/`, `configs/adapters/*/wrappers/` |
| 2026-04-08 | Deprecated skills get `status: deprecated` + `replacement` | `configs/registry/skills/imported/genius/` |
| 2026-04-08 | Empty category directories get `.reserved` marker | `configs/registry/agents/{design,data,growth}/` |
| 2026-04-08 | Registry linter runs before any change | `scripts/validation/lint_registry.py` |

---

## 8. Runtime Capability Matrix

| Capability | Antigravity | Hermes AI |
|-----------|-------------|-----------|
| Terminal access | ✅ Full | ❌ No |
| Filesystem read | ✅ Scoped | ❌ Limited |
| Filesystem write | ✅ Scoped | ❌ Disabled |
| Web search | ⚠️ Limited | ✅ Full |
| Long context | ⚠️ Medium (12K) | ✅ High (32K) |
| Code execution | ✅ Yes | ❌ No |
| Planning mode | ❌ No | ✅ Yes |
| Review mode | ⚠️ Basic | ✅ Advanced |
| Document generation | ✅ Basic | ✅ Advanced |
| Agent mode | Direct/Staged | Planner/Reviewer/Orchestrator |

**Routing Rule:** Use Hermes for planning/research/review. Use Antigravity for implementation/integration/code editing.
