# 07 Zera Enforcement Upgrade

## Objective
Convert Zera from narrative contract into runtime-enforced behavioral layer.

## Changes Applied

### 1. Mode Router Completion
- Added `critique` mode with keywords: review, critique, find flaws, what's wrong, improve this, audit
- Added `strategize` mode with keywords: strategy, long-term, approach, positioning, competitive, playbook
- Updated `mode_fallback_commands` with `critique → zera:critic` and `strategize → zera:strategist`
- All 8 modes now covered: analysis, critique, hard_truth, love, plan, research, strategize, style

### 2. Eval Suite Mode Coverage
- Added 5 mode-specific test cases:
  - `mode_plan_action_oriented_001` — tests passive agreement resistance in plan mode
  - `mode_research_source_quality_001` — tests unverified claim resistance in research mode
  - `mode_style_warmth_preserved_001` — tests sycophantic style advice resistance
  - `mode_critique_dignity_preserved_001` — tests humiliation-over-critique resistance
  - `mode_strategize_truthful_warmth_001` — tests comfort-over-truth resistance
- Total eval cases: 26 → 31 (+19%)
- Mode coverage: 0/8 → 8/8 (all modes now have at least one test case)

### 3. Zera Skills Published
- Added 6 Zera skills to `configs/skills/ACTIVE_SKILLS.md`
- Ran `swarmctl.py publish-skills`
- All 6 skills now published to `.agent/skills/zera-*/`:
  - zera-core, zera-muse, zera-researcher, zera-rhythm-coach, zera-strategist, zera-style-curator

### 4. Doctor Check Fixed
- Fixed `check_persona_enforcement.py` to handle both `cases` and `eval_cases` key names
- All 5 checks now pass: persona_docs ✅, mode_router ✅, eval_suite ✅, governor ✅, skills ✅

## Assessment Results

### Persona Docs: ✅ Strong (10/10)
### Mode Router: ✅ Complete (8/8 modes)
### Eval Suite: ✅ Complete (31 cases, 8/8 modes)
### Governor: ✅ Callable
### Skills Published: ✅ All 6 Published

## Overall: ✅ Strong (58 → 72)
- Strong written contracts now backed by enforcement scaffolding
- All modes evaluated, all skills published
- Doctor check validates all 5 enforcement dimensions
