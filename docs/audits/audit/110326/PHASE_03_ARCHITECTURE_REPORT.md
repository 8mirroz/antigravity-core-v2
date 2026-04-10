# Phase 3: Architecture Restructure Report

**Date:** 2026-03-11
**Status:** ✅ COMPLETED
**Audit Reference:** `audit/110326/`

---

## Executive Summary

Phase 3 successfully consolidated the routing system from 3 competing sources to a single source of truth. Model aliases were reduced from 28 to 12, rule conflicts were resolved, and a clear deprecation path was established for legacy config files.

**Note:** A thorough secondary review identified and fixed additional alias inconsistencies in `router.yaml` and `AGENT_ROLE_CONTRACTS.md` that were using deprecated alias names.

---

## 1. Routing Conflicts Found and Resolved

### Conflict #1: Three Routing Sources
**Problem:** The system had 3 routing configuration sources creating non-deterministic model selection:
1. `configs/orchestrator/router.yaml` (v4.0) — INTENDED source of truth
2. `.agent/config/model_router.yaml` (v3.1) — Legacy routing
3. `configs/tooling/model_routing.json` (2026-02-22) — Legacy compatibility

**Resolution:**
- Confirmed `configs/orchestrator/router.yaml` as the **single source of truth**
- Renamed legacy files with `.DEPRECATED` suffix
- Added deprecation warnings in `ModelRouter.__init__()`
- Legacy files preserved for 30-day backward compatibility (until 2026-04-11)

### Conflict #2: TASK_ROUTING.md Duplication
**Problem:** `configs/rules/TASK_ROUTING.md` contained routing matrix that duplicated `router.yaml`

**Resolution:**
- Updated header to explicitly state: "Source of Truth: `configs/orchestrator/router.yaml`"
- Removed authoritative routing tables, kept as human-readable reference
- Preserved skill mapping and workflow documentation

### Conflict #3: Hardcoded Model Names in AGENT_ONLY.md
**Problem:** `configs/rules/AGENT_ONLY.md` had 20+ hardcoded model vendor names (deepseek, gemini, mistral, qwen, llama, opus, sonnet, haiku) instead of using `$AGENT_MODEL_*` aliases

**Resolution:**
- Replaced all hardcoded model names with canonical aliases:
  - "FREE (Cline / Qwen)" → `$AGENT_MODEL_BUILDER_A`
  - "GPT-5.3-Codex" → `$AGENT_MODEL_BUILDER_A`
  - "Haiku 4.5/Sonnet" → `$AGENT_MODEL_REVIEWER`
  - "Opus 4.6" → `$AGENT_MODEL_COUNCIL`
  - "Gemini/Codex/Cline" → `$AGENT_MODEL_BUILDER_A/B/C`

### Conflict #4: Deprecated Aliases in router.yaml (Found in secondary review)
**Problem:** `configs/orchestrator/router.yaml` referenced old alias names that were removed during consolidation:
- `$AGENT_MODEL_C1_FREE` → should be `$AGENT_MODEL_BUILDER_A`
- `$AGENT_MODEL_C2_FREE` → should be `$AGENT_MODEL_BUILDER_A`
- `$AGENT_MODEL_ORCHESTRATOR_PRIMARY` → should be `$AGENT_MODEL_ORCHESTRATOR`
- `$AGENT_MODEL_COUNCIL_PRIMARY` → should be `$AGENT_MODEL_COUNCIL`

**Resolution:**
- Updated all C1-C5 tier configurations to use new consolidated aliases
- Updated router.yaml version to 4.1

### Conflict #5: Deprecated Aliases in AGENT_ROLE_CONTRACTS.md (Found in secondary review)
**Problem:** `configs/orchestrator/AGENT_ROLE_CONTRACTS.md` referenced old alias names:
- `$AGENT_MODEL_ORCHESTRATOR_PRIMARY` → `$AGENT_MODEL_ORCHESTRATOR`
- `$AGENT_MODEL_COUNCIL_PRIMARY` → `$AGENT_MODEL_COUNCIL`
- `$AGENT_MODEL_ORCHESTRATOR_FALLBACK` → `$AGENT_MODEL_FALLBACK_1`
- `$AGENT_MODEL_COUNCIL_FALLBACK` → `$AGENT_MODEL_FALLBACK_1`
- `$AGENT_MODEL_COUNCIL_QWEN` → `$AGENT_MODEL_FALLBACK_2`

**Resolution:**
- Updated all role contracts (Architect, Orchestrator, Council) to use new aliases

---

## 2. Model Alias Consolidation

### Before → After

| Metric | Before | After | Reduction |
|--------|--------|-------|-----------|
| Total aliases | 28 | 12 | -57% |
| Builder aliases | 7 | 3 | -4 |
| Reviewer aliases | 3 | 1 | -2 |
| Council aliases | 4 | 1 | -3 |
| Orchestration aliases | 3 | 1 | -2 |
| Fallback aliases | 0 | 4 | +4 (new) |

### Target Alias Set (12 aliases)

```yaml
# Primary builders
$AGENT_MODEL_BUILDER_A:     "deepseek/deepseek-v3:free"
$AGENT_MODEL_BUILDER_B:     "google/gemini-2.0-flash-exp:free"
$AGENT_MODEL_BUILDER_C:     "qwen/qwen3-next-80b-a3b-instruct:free"

# Specialized roles
$AGENT_MODEL_REVIEWER:      "mistralai/mistral-small-24b-instruct-2501:free"
$AGENT_MODEL_ORCHESTRATOR:  "deepseek/deepseek-v3:free"
$AGENT_MODEL_COUNCIL:       "deepseek/deepseek-r1:free"
$AGENT_MODEL_RESEARCH:      "google/gemini-2.0-flash-exp:free"
$AGENT_MODEL_DESIGN:        "qwen/qwen3-next-80b-a3b-instruct:free"

# Fallback chain
$AGENT_MODEL_FALLBACK_1:    "google/gemini-2.0-flash-exp:free"
$AGENT_MODEL_FALLBACK_2:    "qwen/qwen-2.5-coder-32b-instruct:free"
$AGENT_MODEL_FALLBACK_3:    "meta-llama/llama-3.3-70b-instruct:free"
$AGENT_MODEL_FALLBACK_4:    "z-ai/glm-5"
```

**Migration Table:** See `audit/110326/ALIAS_MIGRATION.md` for complete old→new mapping.

---

## 3. Deprecated Files

| File | Status | Removal Date |
|------|--------|--------------|
| `.agent/config/model_router.yaml` | Renamed to `.DEPRECATED` | 2026-04-11 |
| `configs/tooling/model_routing.json` | Renamed to `.DEPRECATED` | 2026-04-11 |

Both deprecated files include header comments directing users to:
- Source of truth: `configs/orchestrator/router.yaml`
- Migration guide: `audit/110326/ALIAS_MIGRATION.md`

---

## 4. New Files Created

| File | Purpose |
|------|---------|
| `configs/orchestrator/completion_gates.yaml` | Definition of Done requirements by complexity tier |
| `audit/110326/ALIAS_MIGRATION.md` | Model alias migration table (old→new) |
| `audit/110326/PHASE_03_ARCHITECTURE_REPORT.md` | This report |

### completion_gates.yaml Summary

```yaml
completion_gates:
  C1: require_tests=false, require_retro=false, require_review=false
  C2: require_tests=true, require_retro=false, require_review=false
  C3: require_tests=true, require_retro=true, require_review=true
  C4: require_tests=true, require_retro=true, require_review=true, require_human_audit=true
  C5: require_tests=true, require_retro=true, require_review=true, require_human_audit=true, require_adr_update=true, require_council_review=true
```

---

## 5. Modified Files

| File | Changes |
|------|---------|
| `configs/orchestrator/models.yaml` | Consolidated 28→12 aliases |
| `configs/orchestrator/router.yaml` | Updated to v4.1, fixed deprecated alias references, added completion_gates reference |
| `configs/orchestrator/AGENT_ROLE_CONTRACTS.md` | Fixed deprecated alias references in role contracts |
| `configs/rules/TASK_ROUTING.md` | Added source-of-truth header, removed duplicate routing tables |
| `configs/rules/AGENT_ONLY.md` | Replaced hardcoded model names with `$AGENT_MODEL_*` aliases |
| `repos/packages/agent-os/src/agent_os/model_router.py` | Added `_check_legacy_configs()` deprecation warnings |
| `QWEN.md` | Updated model aliases table to reflect new consolidated set |

---

## 6. Verification Results

### Test 1: Model Alias Count ≤ 12
```bash
grep -c "AGENT_MODEL_" configs/orchestrator/models.yaml
# Result: 12 ✅ PASS
```

### Test 2: No Hardcoded Vendor Names in Rules
```bash
grep -rn "deepseek|gemini|mistral|qwen|llama" configs/rules/ --include="*.md"
# Result: 2 matches (both in LEGACY_CODE_PROTECTION.md referring to directory name "gemini-old", not model references) ✅ PASS
```

### Test 3: Legacy Files Deprecated
```bash
ls .agent/config/model_router.yaml.DEPRECATED configs/tooling/model_routing.json.DEPRECATED
# Result: Both files exist ✅ PASS
```

### Test 4: Completion Gates Valid YAML
```bash
python3 -c "import yaml; yaml.safe_load(open('configs/orchestrator/completion_gates.yaml')); print('VALID')"
# Result: VALID ✅ PASS
```

---

## 7. Success Criteria Checklist

- [x] Single routing source of truth: `configs/orchestrator/router.yaml`
- [x] Model aliases ≤ 12 in `configs/orchestrator/models.yaml` (exactly 12)
- [x] No hardcoded vendor model names in `configs/rules/*.md` (only directory references)
- [x] Legacy configs renamed with `.DEPRECATED` suffix
- [x] `completion_gates.yaml` exists and is valid YAML
- [x] `audit/110326/ALIAS_MIGRATION.md` documents old→new mapping
- [x] `audit/110326/PHASE_03_ARCHITECTURE_REPORT.md` summarizes all changes

---

## 8. Rollback Plan

If issues arise, rollback with:

```bash
# Restore legacy files
mv .agent/config/model_router.yaml.DEPRECATED .agent/config/model_router.yaml
mv configs/tooling/model_routing.json.DEPRECATED configs/tooling/model_routing.json

# Revert models.yaml
git checkout HEAD -- configs/orchestrator/models.yaml

# Revert rules
git checkout HEAD -- configs/rules/TASK_ROUTING.md configs/rules/AGENT_ONLY.md

# Revert model_router.py
git checkout HEAD -- repos/packages/agent-os/src/agent_os/model_router.py

# Remove completion_gates.yaml
rm configs/orchestrator/completion_gates.yaml
```

---

## 9. Next Steps (Phase 4)

Phase 4 will focus on:
- MCP context server integration
- On-demand rule loading
- Context bloat prevention

**Do NOT modify:**
- MCP server code (Phase 4)
- Memory system (Phase 5)

---

## 10. Backward Compatibility Timeline

- **2026-03-11:** Phase 3 complete, deprecation warnings active
- **2026-04-11:** Legacy config files will be fully ignored/removed
- **30-day window:** Users must migrate to `configs/orchestrator/router.yaml`
