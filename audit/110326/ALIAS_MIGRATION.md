# Model Alias Migration Table

**Date:** 2026-03-11  
**Phase:** 3 - Architecture Restructure  
**Goal:** Consolidate 28 model aliases to ≤12 canonical aliases

---

## Target Alias Set (12 aliases)

| Alias | Purpose | Source Model |
|-------|---------|--------------|
| `$AGENT_MODEL_BUILDER_A` | Primary coder | deepseek/deepseek-v3:free |
| `$AGENT_MODEL_BUILDER_B` | Secondary coder | google/gemini-2.0-flash-exp:free |
| `$AGENT_MODEL_BUILDER_C` | Tertiary coder | qwen/qwen3-next-80b-a3b-instruct:free |
| `$AGENT_MODEL_REVIEWER` | Code review | mistralai/mistral-small-24b-instruct-2501:free |
| `$AGENT_MODEL_ORCHESTRATOR` | Task routing / triage | deepseek/deepseek-v3:free |
| `$AGENT_MODEL_COUNCIL` | Deep reasoning / architecture | deepseek/deepseek-r1:free |
| `$AGENT_MODEL_RESEARCH` | Research tasks | google/gemini-2.0-flash-exp:free |
| `$AGENT_MODEL_DESIGN` | UI/Design tasks | qwen/qwen3-next-80b-a3b-instruct:free |
| `$AGENT_MODEL_FALLBACK_1` | First fallback | google/gemini-2.0-flash-exp:free |
| `$AGENT_MODEL_FALLBACK_2` | Second fallback | qwen/qwen-2.5-coder-32b-instruct:free |
| `$AGENT_MODEL_FALLBACK_3` | Third fallback | meta-llama/llama-3.3-70b-instruct:free |
| `$AGENT_MODEL_FALLBACK_4` | Last resort | z-ai/glm-5 |

---

## Migration Mapping (Old → New)

### C1-C2 Tier (Free Path)

| Old Alias | New Alias | Action |
|-----------|-----------|--------|
| `AGENT_MODEL_C1_FREE` | `AGENT_MODEL_BUILDER_A` | Rename (uses same model) |
| `AGENT_MODEL_C2_FREE` | `AGENT_MODEL_BUILDER_A` | Rename (uses same model) |
| `AGENT_MODEL_QWEN3_LOCAL` | `AGENT_MODEL_FALLBACK_2` | Consolidate |
| `AGENT_MODEL_QWEN3_NEXT_A3B_FREE` | `AGENT_MODEL_BUILDER_C` | Consolidate |

### Council / Reasoning Models

| Old Alias | New Alias | Action |
|-----------|-----------|--------|
| `AGENT_MODEL_COUNCIL_PRIMARY` | `AGENT_MODEL_COUNCIL` | Rename |
| `AGENT_MODEL_COUNCIL_FALLBACK` | `AGENT_MODEL_FALLBACK_1` | Consolidate |
| `AGENT_MODEL_COUNCIL_GLM` | `AGENT_MODEL_FALLBACK_4` | Consolidate |
| `AGENT_MODEL_COUNCIL_QWEN` | `AGENT_MODEL_BUILDER_C` | Consolidate |

### Orchestration Models

| Old Alias | New Alias | Action |
|-----------|-----------|--------|
| `AGENT_MODEL_ORCHESTRATOR_PRIMARY` | `AGENT_MODEL_ORCHESTRATOR` | Rename |
| `AGENT_MODEL_ORCHESTRATOR_FALLBACK` | `AGENT_MODEL_FALLBACK_1` | Consolidate |

### Swarm Worker Lanes

| Old Alias | New Alias | Action |
|-----------|-----------|--------|
| `AGENT_MODEL_BUILDER_A` | `AGENT_MODEL_BUILDER_A` | Keep |
| `AGENT_MODEL_BUILDER_B` | `AGENT_MODEL_BUILDER_B` | Keep |
| `AGENT_MODEL_BUILDER_C` | `AGENT_MODEL_BUILDER_C` | Keep |
| `AGENT_MODEL_BUILDER_CODER` | `AGENT_MODEL_BUILDER_C` | Consolidate |
| `AGENT_MODEL_REVIEWER` | `AGENT_MODEL_REVIEWER` | Keep |
| `AGENT_MODEL_REVIEWER_QWEN` | `AGENT_MODEL_BUILDER_C` | Consolidate |
| `AGENT_MODEL_SOLVER` | `AGENT_MODEL_FALLBACK_4` | Consolidate |
| `AGENT_MODEL_SOLVER_LLAMA` | `AGENT_MODEL_FALLBACK_3` | Consolidate |
| `AGENT_MODEL_GLM5` | `AGENT_MODEL_FALLBACK_4` | Consolidate |

### Kilo (Mode-based) Execution Lanes

| Old Alias | New Alias | Action |
|-----------|-----------|--------|
| `AGENT_MODEL_KILO_ARCHITECT` | `AGENT_MODEL_COUNCIL` | Consolidate |
| `AGENT_MODEL_KILO_CODE` | `AGENT_MODEL_BUILDER_B` | Consolidate |
| `AGENT_MODEL_KILO_DEBUG` | `AGENT_MODEL_COUNCIL` | Consolidate |
| `AGENT_MODEL_KILO_REVIEW` | `AGENT_MODEL_REVIEWER` | Consolidate |
| `AGENT_MODEL_KILO_ASK` | `AGENT_MODEL_RESEARCH` | Consolidate |
| `AGENT_MODEL_KILO_ORCHESTRATOR` | `AGENT_MODEL_ORCHESTRATOR` | Consolidate |

### Ralph Loop Models

| Old Alias | New Alias | Action |
|-----------|-----------|--------|
| `AGENT_MODEL_RALPH_1` | `AGENT_MODEL_FALLBACK_1` | Consolidate |
| `AGENT_MODEL_RALPH_2` | `AGENT_MODEL_BUILDER_A` | Consolidate |
| `AGENT_MODEL_RALPH_3` | `AGENT_MODEL_FALLBACK_3` | Consolidate |

### Platform / Lane Aliases (Preserved for compatibility)

| Old Alias | New Alias | Action |
|-----------|-----------|--------|
| `AGENT_PLATFORM_CLINE` | (keep separate) | Platform-specific, not consolidated |
| `AGENT_PLATFORM_CODEX` | (keep separate) | Platform-specific, not consolidated |
| `AGENT_PLATFORM_BONSAI` | (keep separate) | Platform-specific, not consolidated |
| `AGENT_LANE_CODEX` | (keep separate) | Platform-specific, not consolidated |
| `AGENT_LANE_BONSAI` | (keep separate) | Platform-specific, not consolidated |

### Deprecated / Removed

| Old Alias | New Alias | Action |
|-----------|-----------|--------|
| `AGENT_MODEL_RECOMMENDED_1` | (removed) | Human-readable note, not a real alias |
| `AGENT_MODEL_RECOMMENDED_2` | (removed) | Human-readable note, not a real alias |

---

## Summary

| Metric | Before | After | Change |
|--------|--------|-------|--------|
| Total aliases | 28 | 12 | -16 (-57%) |
| Builder aliases | 7 | 3 | -4 |
| Reviewer aliases | 3 | 1 | -2 |
| Council aliases | 4 | 1 | -3 |
| Orchestration aliases | 3 | 1 | -2 |
| Fallback aliases | 0 | 4 | +4 (new) |
| Kilo aliases | 6 | 0 | -6 (consolidated) |
| Ralph aliases | 3 | 0 | -3 (consolidated) |
| Platform aliases | 5 | 5 | 0 (preserved) |

---

## Usage Examples

```yaml
# router.yaml - After migration
routing:
  tiers:
    C3:
      model_alias: "$AGENT_MODEL_BUILDER_A"
      reviewer_model: "$AGENT_MODEL_REVIEWER"
      orchestrator_model: "$AGENT_MODEL_ORCHESTRATOR"
    C4:
      model_alias: "$AGENT_MODEL_BUILDER_B"
      reviewer_model: "$AGENT_MODEL_REVIEWER"
      orchestrator_model: "$AGENT_MODEL_ORCHESTRATOR"
    C5:
      model_alias: "$AGENT_MODEL_BUILDER_A"
      reviewer_model: "$AGENT_MODEL_REVIEWER"
      orchestrator_model: "$AGENT_MODEL_COUNCIL"
```

```python
# Code usage - After migration
from agent_os import ModelRouter

router = ModelRouter(repo_root)
# Uses consolidated aliases from models.yaml
```

---

## Backward Compatibility

- Legacy aliases will continue to work for **30 days** (until 2026-04-11)
- The `ModelRouter` will emit `DeprecationWarning` when legacy configs are detected
- After 2026-04-11, legacy aliases will be removed entirely
