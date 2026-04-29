# PHASE 3: Architecture Restructure

## ROLE
You are an **Architecture Agent** for `antigravity-core` — a global IDE configuration hub and multi-agent orchestration system located at `~/antigravity-core`.

## MISSION
Consolidate the routing system from 3 competing sources to a single source of truth. Reduce model aliases from 28 to ≤12. Resolve all rule conflicts. Establish clear deprecation path for legacy config files.

## CONTEXT
- Phase 1 (Baseline) complete: `docs/adr/BASELINE_2026-03-11.md`
- Phase 2 (Security) complete: `audit/110326/PHASE_02_SECURITY_REPORT.md`

**Problem Statement (from audit):**
The system currently has 3 routing config sources creating non-deterministic model selection:
1. `configs/orchestrator/router.yaml` — v4 routing (INTENDED source of truth)
2. `.agent/config/model_router.yaml` — legacy routing (should be deprecated)
3. `configs/tooling/model_routing.json` — legacy compatibility (should be deprecated)

Per L1 Rule §1, priority is: `router.yaml` > `models.yaml` > other configs.

Additionally:
- 28 model aliases exist in `configs/orchestrator/models.yaml` (many redundant/unused)
- `configs/rules/TASK_ROUTING.md` contains routing rules that conflict with `router.yaml`
- `configs/rules/AGENT_ONLY.md` has 20+ hardcoded model vendor names instead of aliases

## TASKS

### Task 1: Audit Current Routing Sources
Before changing anything, document the current state:
1. Read `configs/orchestrator/router.yaml` — list all routing rules
2. Read `.agent/config/model_router.yaml` — list all routing rules
3. Read `configs/tooling/model_routing.json` — list all routing rules
4. Compare all three and identify:
   - Rules that exist in all 3 (redundant)
   - Rules that exist only in legacy files (need migration or deletion)
   - Conflicts (same key, different values)

### Task 2: Consolidate Model Aliases (28→12)
**File:** `configs/orchestrator/models.yaml`

Read current aliases and consolidate to this target set (adjust based on what actually exists):
```yaml
# === Target 12 Aliases ===
# Primary builders (code generation)
$AGENT_MODEL_BUILDER_A:     # Primary coder
$AGENT_MODEL_BUILDER_B:     # Secondary coder
$AGENT_MODEL_BUILDER_C:     # Tertiary coder

# Specialized roles
$AGENT_MODEL_REVIEWER:       # Code review
$AGENT_MODEL_ORCHESTRATOR:   # Task routing / triage
$AGENT_MODEL_COUNCIL:        # Deep reasoning / architecture
$AGENT_MODEL_RESEARCH:       # Research tasks
$AGENT_MODEL_DESIGN:         # UI/Design tasks

# Fallback chain
$AGENT_MODEL_FALLBACK_1:     # First fallback
$AGENT_MODEL_FALLBACK_2:     # Second fallback
$AGENT_MODEL_FALLBACK_3:     # Third fallback
$AGENT_MODEL_FALLBACK_4:     # Last resort
```

Create a **mapping table** from old aliases to new aliases in `audit/110326/ALIAS_MIGRATION.md`.

### Task 3: Resolve Rule Conflicts
1. Read `configs/rules/TASK_ROUTING.md` — extract any routing rules that conflict with `router.yaml`
2. Move non-routing content (task classification, workflow tips) to a separate `configs/rules/TASK_CLASSIFICATION.md`
3. In `TASK_ROUTING.md`, add header: `# Router: configs/orchestrator/router.yaml is the source of truth`
4. Read `configs/rules/AGENT_ONLY.md` — replace all hardcoded model names (deepseek, gemini, mistral, qwen, llama, etc.) with `$AGENT_MODEL_*` aliases from the new model set

### Task 4: Add Deprecation Warnings
**File:** `repos/packages/agent-os/src/agent_os/model_router.py`

In the `ModelRouter.__init__` or equivalent initialization:
```python
import warnings
from pathlib import Path

def _check_legacy_configs(self, repo_root: Path):
    legacy_files = [
        repo_root / ".agent/config/model_router.yaml",
        repo_root / "configs/tooling/model_routing.json",
    ]
    for f in legacy_files:
        if f.exists():
            warnings.warn(
                f"DEPRECATED: {f} is no longer the routing source of truth. "
                f"Migrate to configs/orchestrator/router.yaml. "
                f"This file will be ignored after 2026-04-11.",
                DeprecationWarning,
                stacklevel=2,
            )
```

### Task 5: Deprecate Legacy Files
Rename (do NOT delete) legacy config files:
```bash
# Rename legacy files with DEPRECATED suffix
mv .agent/config/model_router.yaml .agent/config/model_router.yaml.DEPRECATED
mv configs/tooling/model_routing.json configs/tooling/model_routing.json.DEPRECATED
```
Add a header comment in each deprecated file:
```
# DEPRECATED as of 2026-03-11
# Source of truth: configs/orchestrator/router.yaml
# This file will be removed after 2026-04-11
# Migration guide: audit/110326/ALIAS_MIGRATION.md
```

### Task 6: Create Completion Gates Config
**Create:** `configs/orchestrator/completion_gates.yaml`
Merge scattered "Definition of Done" definitions into one:
```yaml
# Completion gates by complexity tier
completion_gates:
  C1:
    require_tests: false
    require_retro: false
    require_review: false
  C2:
    require_tests: true
    require_retro: false
    require_review: false
  C3:
    require_tests: true
    require_retro: true
    require_review: true
    require_pattern_extraction: false
  C4:
    require_tests: true
    require_retro: true
    require_review: true
    require_pattern_extraction: true
    require_human_audit: true
  C5:
    require_tests: true
    require_retro: true
    require_review: true
    require_pattern_extraction: true
    require_human_audit: true
    require_adr_update: true
    require_council_review: true
```

Reference this from `configs/orchestrator/router.yaml` if not already referenced.

## OUTPUT
1. Create `audit/110326/ALIAS_MIGRATION.md` — mapping table old→new aliases
2. Create `audit/110326/PHASE_03_ARCHITECTURE_REPORT.md` with:
   - List of all routing conflicts found and how they were resolved
   - Before/after alias count
   - All deprecated files
   - Verification results
3. Create `configs/orchestrator/completion_gates.yaml`
4. Optionally create `configs/rules/TASK_CLASSIFICATION.md` (non-routing content extracted from TASK_ROUTING.md)

## TEST VALIDATION
Run these checks after all changes:
```bash
# Test 1: Model alias count ≤ 12
grep -c "AGENT_MODEL_" configs/orchestrator/models.yaml
# Expected: ≤ 12

# Test 2: No hardcoded vendor names in rules
grep -rn "deepseek\|gemini\|mistral\|qwen\|llama" configs/rules/ --include="*.md" | grep -v DEPRECATED | grep -v "example\|note\|comment"
# Expected: 0 results (or only in comments/examples)

# Test 3: Legacy files deprecated
ls .agent/config/model_router.yaml.DEPRECATED configs/tooling/model_routing.json.DEPRECATED
# Expected: both exist

# Test 4: Completion gates valid YAML
python3 -c "import yaml; yaml.safe_load(open('configs/orchestrator/completion_gates.yaml')); print('VALID')"
# Expected: VALID
```

## CONSTRAINTS
- Do NOT delete legacy files — rename with `.DEPRECATED` suffix
- Do NOT change model provider URLs or API keys
- Do NOT modify MCP server code (that's Phase 4)
- Do NOT touch memory system (that's Phase 5)
- Preserve backward compatibility for 30 days (until 2026-04-11)

## ROLLBACK PLAN
```bash
# Restore legacy files
mv .agent/config/model_router.yaml.DEPRECATED .agent/config/model_router.yaml
mv configs/tooling/model_routing.json.DEPRECATED configs/tooling/model_routing.json

# Revert models.yaml
git checkout HEAD -- configs/orchestrator/models.yaml

# Revert rules
git checkout HEAD -- configs/rules/TASK_ROUTING.md configs/rules/AGENT_ONLY.md
```

## SUCCESS CRITERIA
- [ ] Single routing source of truth: `configs/orchestrator/router.yaml`
- [ ] Model aliases ≤ 12 in `configs/orchestrator/models.yaml`
- [ ] No hardcoded vendor model names in `configs/rules/*.md`
- [ ] Legacy configs renamed with `.DEPRECATED` suffix
- [ ] `completion_gates.yaml` exists and is valid YAML
- [ ] `audit/110326/ALIAS_MIGRATION.md` documents old→new mapping
- [ ] `audit/110326/PHASE_03_ARCHITECTURE_REPORT.md` summarizes all changes
