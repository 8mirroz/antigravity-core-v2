# PHASE 6: Agent Workflow Redesign

## ROLE
You are a **Workflow Architect Agent** for `antigravity-core` — a global IDE configuration hub and multi-agent orchestration system located at `~/antigravity-core`.

## MISSION
Fix critical logic bugs in 6 workflow blocks, deploy compressed prompt templates (64% token savings), and formalize role contracts for all 7 agent types.

## CONTEXT
- Phase 3 (Architecture) complete: routing consolidated, aliases reduced to ≤12
- Phase 5 (Memory) complete: BM25 retrieval and working memory operational
- Workflow audit identified 6 logic blocks with bugs or missing functionality
- Prompt compression analysis shows 64% token savings possible (10,700→3,850 tokens/session)
- 7 agent roles currently lack formal contracts, causing "role bleed"

Reference documents in `audit/110326/`:
- `05_WORKFLOW_REWRITES.md` — detailed fix specs for all 6 blocks
- `06_ROLE_CONTRACTS.md` — role definitions
- `07_PROMPT_TEMPLATES.md` — compressed template library

## TASKS

### Task 0: Backup Current Workflows
```bash
cp -r .agent/workflows/ .agent/workflows.backup_$(date +%Y%m%d)/
```

### Task 1: Fix Ralph's Loop Stopping Conditions
**File:** `.agent/workflows/ralph-loop.md`

Current problem: Missing priority ordering in stopping conditions leads to premature/late termination.

Fix with this strict priority-ordered decision table:
```
STOPPING LOGIC (check in this exact order):
1. IF iterations >= max_iterations (7) → STOP (hard limit)
2. IF best_score >= min_score (0.70) AND iterations >= min_iterations (3) → STOP (good enough)
3. IF score_delta < plateau_delta (0.05) AND iterations >= plateau_min_iterations (5) → STOP (plateau)
4. ELSE → CONTINUE
```

Add the decision table as a visible comment block in the workflow file.

### Task 2: Fix Error Healing Escalation Tree
**File:** `.agent/workflows/error-healing.md`

Current problem: After max retries (3), the workflow has no defined escalation path.

Add this escalation decision tree:
```
ESCALATION TREE (after 3 failed fix attempts):
├── Error involves external dependency?
│   └── YES → Escalate to swarm (C4), include dependency version info
├── Error involves architecture/system design?
│   └── YES → Escalate to Architect Agent with full context dump
├── Error requires information the agent doesn't have?
│   └── YES → Ask user for clarification (provide specific questions)
└── Default
    └── Escalate to Quality Path (C3) with full error trace
```

### Task 3: Fix Multi-Agent Handoff Protocol
**File:** `.agent/workflows/multi-agent-routing.md` (or `.agent/workflows/multi-agent-routing-v3-free-first.md`)

Current problem: No deadlock detection, infinite handoff chains possible.

Add these safeguards:
```
HANDOFF RULES:
1. Max chain depth: 2 handoffs (A→B→C, no further)
2. No circular handoffs (A→B→A is forbidden)
3. Every handoff includes: task_summary, completed_work, remaining_work, context_files
4. Timeout: 10 minutes per agent step. If exceeded → escalate to user
5. Dead-letter queue: If handoff target agent is unavailable → log + notify user
```

### Task 4: Enforce Self-Learning Retro (Completion Gate)
**File:** `configs/orchestrator/completion_gates.yaml` (created in Phase 3)

Ensure these gates are enforced:
```yaml
completion_gates:
  C3:
    require_retro: true
    retro_path: "docs/ki/retro_{task_id}.md"
    block_completion_until: "retro_written"
  C4:
    require_retro: true
    require_pattern_extraction: true
    pattern_path: "docs/patterns/"
    block_completion_until: "retro_written AND pattern_extracted"
  C5:
    require_retro: true
    require_pattern_extraction: true
    require_adr_update: true
    require_council_review: true
    block_completion_until: "all_gates_passed"
```

### Task 5: Deploy Compressed Prompt Templates
**Create directory:** `.agent/templates/compressed/`

Create these 7 template files using the compressed format from `audit/110326/07_PROMPT_TEMPLATES.md`:

1. **`T1_role_definition.md`** — Compressed role/preamble (60-70% savings)
2. **`T2_constraint_spec.md`** — Required parameters and validation rules (70% savings)
3. **`T3_workflow_step.md`** — Multi-step workflow instructions (50-60% savings)
4. **`T4_thinking_req.md`** — Sequential thinking prompts (55% savings)
5. **`T5_template_ref.md`** — Externalized template references (90% savings)
6. **`T6_human_checkpoint.md`** — User confirmation points (65% savings)
7. **`T7_completion.md`** — End-of-workflow validation (50% savings)

Also compress these existing workflows (inline, within their files):
- `brainstorming` skill: target 120→45 lines in `.agent/skills/brainstorming/SKILL.md`
- Save original as `.agent/skills/brainstorming/SKILL.md.verbose_backup`

### Task 6: Deploy Role Contracts
**Create directory:** `configs/orchestrator/role_contracts/`

Create 7 YAML contract files. Each contract follows this schema:
```yaml
role:
  name: ""                    # Role identifier
  display_name: ""            # Human-readable name
  model_alias: ""             # $AGENT_MODEL_* alias to use

responsibilities:
  - ""                        # What this role MUST do

forbidden_from:
  - ""                        # What this role MUST NOT do

handoff_triggers:
  - condition: ""
    target_role: ""
    context_required: []

escalation_path:
  - level: 1
    action: ""
  - level: 2
    action: ""

constraints:
  token_budget: 0             # Max tokens per session
  max_tool_calls: 0           # Max tool invocations
  max_files_modified: 0       # Max files changed in one session

quality_gates:
  - ""                        # Gates this role must pass
```

**Create these 7 files:**

1. **`architect.yaml`** — System design, ADRs, tech stack decisions. Forbidden from: writing implementation code.
2. **`engineer.yaml`** — Feature implementation, bug fixes, tests. Forbidden from: architecture decisions, production deploys without review.
3. **`design_lead.yaml`** — UI/UX, design system, tokens. Forbidden from: backend logic, database changes.
4. **`reviewer.yaml`** — Code review, quality checks. Forbidden from: direct code modification (suggest only).
5. **`routine_worker.yaml`** — C1-C2 tasks, config changes, formatting. Forbidden from: architecture changes, security modifications.
6. **`orchestrator.yaml`** — Task routing, delegation, progress tracking. Forbidden from: direct implementation.
7. **`council.yaml`** — Deep reasoning, conflict resolution, architecture review. Forbidden from: routine tasks (C1-C2).

## OUTPUT
Create `audit/110326/PHASE_06_WORKFLOW_REPORT.md` with:
- All 6 workflow bug fixes with before/after comparison
- Template token savings measurement (actual word/token count comparison)
- Role contract summary table
- Test results

## TEST VALIDATION

```bash
# Test 1: Ralph's Loop decision table
# Create test scenarios for all 4 stopping conditions
# Each must produce the correct STOP/CONTINUE output

# Test 2: Error healing escalation
# Simulate: 3 failed attempts with "external dependency" error
# Verify: escalation message mentions "swarm (C4)"

# Test 3: Handoff chain limit
# Simulate: A→B→C→D should be blocked at step C→D

# Test 4: Token reduction
# Count words in compressed templates vs originals
wc -w .agent/templates/compressed/*.md | tail -1
# Compare to: wc -w of equivalent original sections

# Test 5: Role contracts valid YAML
python3 -c "
import yaml
from pathlib import Path
contracts_dir = Path('configs/orchestrator/role_contracts')
for f in contracts_dir.glob('*.yaml'):
    data = yaml.safe_load(f.read_text())
    assert 'role' in data, f'{f.name}: missing role section'
    assert 'responsibilities' in data, f'{f.name}: missing responsibilities'
    assert 'forbidden_from' in data, f'{f.name}: missing forbidden_from'
    print(f'✅ {f.name}')
print('All contracts valid')
"

# Test 6: Completion gates updated
python3 -c "
import yaml
gates = yaml.safe_load(open('configs/orchestrator/completion_gates.yaml'))
assert gates['completion_gates']['C3']['require_retro'] == True
assert gates['completion_gates']['C5']['require_council_review'] == True
print('✅ Completion gates correct')
"
```

## CONSTRAINTS
- Backup workflows FIRST before any changes
- Do NOT modify routing logic or model aliases (Phase 3 is done)
- Do NOT modify memory system code (Phase 5 is done)
- Do NOT modify MCP servers (Phase 4 is done)
- Preserve existing workflow functionality — only fix bugs and add missing features
- Brainstorming compression: keep all functional capability, reduce verbosity only

## ROLLBACK PLAN
```bash
# Restore workflows from backup
cp -r .agent/workflows.backup_*/* .agent/workflows/

# Remove compressed templates (no system dependency on them)
rm -rf .agent/templates/compressed/

# Remove role contracts (no runtime enforcement)
rm -rf configs/orchestrator/role_contracts/

# Revert completion gates
git checkout HEAD -- configs/orchestrator/completion_gates.yaml

# Restore brainstorming skill
mv .agent/skills/brainstorming/SKILL.md.verbose_backup .agent/skills/brainstorming/SKILL.md
```

## SUCCESS CRITERIA
- [ ] Ralph's Loop stopping logic follows strict priority order (test proves it)
- [ ] Error healing has defined escalation tree with 4 paths
- [ ] Handoff protocol enforces max chain depth of 2
- [ ] Completion gates require retro for C3+
- [ ] 7 compressed templates exist in `.agent/templates/compressed/`
- [ ] 7 role contracts exist in `configs/orchestrator/role_contracts/` and pass YAML validation
- [ ] Brainstorming skill compressed (verify line count reduction)
- [ ] Workflow backup exists
- [ ] `audit/110326/PHASE_06_WORKFLOW_REPORT.md` summarizes all changes
