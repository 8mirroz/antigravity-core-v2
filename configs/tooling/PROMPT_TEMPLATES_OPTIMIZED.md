# Prompt OS v4.5 Full Spec
**Version:** 4.5  
**Status:** First-Draft Baseline  
**Canonical Path:** `configs/tooling/PROMPT_TEMPLATES_OPTIMIZED.md`

Prompt OS v4.5 is a production-oriented cognitive runtime for engineering agents. It optimizes for verified outcomes per token, per unit time, and per unit risk, while continuously rejecting inefficient behavior and reinforcing strategies with measurable payoff.

**Migration Note:** This path remains the stable entrypoint for prompt-runtime documentation. The former compression-only template library is preserved below as appendices because prompt compression is now one subsystem inside the broader Prompt OS runtime.

## 1. Purpose

Prompt OS v4.5 exists to move the agent stack from static prompt bundles to a measurable, routable runtime. The runtime must:

- compile prompts instead of hand-writing every runtime instruction
- route work through adaptive execution graphs
- deliver typed, budgeted context instead of raw dumps
- verify according to risk and blast radius
- detect ritualistic overhead and disable it
- learn reusable patterns from successful and failed runs
- promote policy updates only after replay-tested evidence

## 2. Design Goals

### Primary Goals

- Solve engineering tasks reliably.
- Reduce unnecessary prompt and token overhead.
- Use deeper reasoning only when it improves outcomes.
- Detect and disable low-value ritual behavior.
- Learn reusable patterns from both successful and failed runs.
- Adapt routing and strategy policy from measured performance.

### Non-Goals

- Human-like personality simulation.
- Unbounded autonomous action without verification.
- Permanent retention of all intermediate reasoning.
- Static workflow definitions that never evolve.

## 3. System Principles

### 3.1 Efficiency Charter

1. Do not spend deep reasoning where pattern match is sufficient.
2. Do not use swarm when a single-agent path is enough.
3. Do not load context unless it is expected to affect a decision.
4. Do not preserve workflow steps that fail value tests.
5. Prefer reversible minimal changes over broad speculative edits.
6. Optimize for verified success per token, not raw success alone.
7. Separate stable policy from dynamic task context.
8. Compress intermediate artifacts aggressively unless safety requires lossless handling.

### 3.2 Execution Principles

- Stable instructions should be cache-friendly.
- Context should be typed, filtered, and budgeted.
- Verification intensity should depend on risk.
- Retries must mutate, not repeat.
- Strategies should compete based on empirical payoff.
- Policy updates must be tested before promotion.

## 4. High-Level Architecture

```yaml
prompt_os_v4_5:
  runtime_layers:
    - stable_kernel
    - prompt_ir
    - routing_engine
    - context_supply_chain
    - execution_graph_engine
    - verification_engine

  adaptation_layers:
    - self_analysis_engine
    - evaluation_harness
    - strategy_selection_engine
    - policy_pruning_engine
    - ritual_detection_engine
    - drift_detection_engine
    - learning_distiller

  control_layers:
    - confidence_calibration
    - assumption_tracking
    - self_refusal_engine
    - kill_switches
    - meta_retro
```

## 5. Core Runtime Components

### 5.1 Stable Kernel

The stable kernel is the smallest reusable instruction layer. It defines invariant rules for execution, reporting, and completion gates.

```yaml
stable_kernel:
  objective: maximize_verified_success
  rules:
    - preserve_public_contracts_unless_explicitly_allowed
    - prefer_minimal_reversible_changes
    - report_verification_results_explicitly
    - block_completion_if_required_gates_fail
```

### 5.2 Prompt IR

Prompt IR is the compiled representation emitted by the runtime compiler.

```xml
<runtime ir="4.5">
  <agent mode="debugger" caps="classify,patch,verify,learn"/>
  <budget in="1400" out="700"/>
  <ctx include="error_signature_pack,repo_slice_pack,verification_pack"/>
  <gate id="research" if="ambiguity>0.6"/>
  <op id="1" code="CLASSIFY"/>
  <op id="2" code="MATCH_PATTERN"/>
  <op id="3" code="SELECT_STRATEGY"/>
  <op id="4" code="EXECUTE"/>
  <op id="5" code="VERIFY"/>
  <op id="6" code="ANALYZE_RUN"/>
  <schema output="execution_report_v3"/>
</runtime>
```

### 5.3 Routing Engine

The router maps task characteristics to execution lanes and initial strategy families.

```yaml
routing_vector:
  task_type: T2
  complexity: C3
  ambiguity: 0.42
  blast_radius: 0.63
  reversibility: 0.85
  novelty: 0.71
  external_dependency_risk: 0.30
  verification_cost: 0.44
  known_pattern_match: false
```

### 5.4 Context Supply Chain

Context is delivered as typed, filtered packs, not ad hoc dumps.

```yaml
context_supply_chain:
  sources:
    - repository
    - logs
    - tests
    - PRD
    - ADR
    - retros
    - pattern_library
  filters:
    - relevance_filter
    - freshness_filter
    - duplication_filter
    - entropy_filter
    - risk_relevance_filter
  packers:
    - repo_slice_pack
    - error_signature_pack
    - architecture_pack
    - verification_pack
    - task_execution_pack
```

### 5.5 Execution Graph Engine

Execution is graph-based rather than purely linear so the runtime can branch by entropy, verification status, or failure mode.

```yaml
graph:
  start: classify
  nodes:
    classify:
      next:
        low_entropy: direct_execute
        medium_entropy: plan
        high_entropy: swarm_research
    plan:
      next:
        verified_plan: execute
        uncertain: counterfactual_check
    swarm_research:
      next:
        condensed_findings: plan
    execute:
      next:
        pass: verify
        fail: recovery_loop
    recovery_loop:
      next:
        retry_ok: execute
        retry_exhausted: escalate
    verify:
      next:
        verified: analyze_run
        failed: recovery_loop
    analyze_run:
      next:
        complete: distill_learning
    distill_learning:
      terminal: true
```

### 5.6 Verification Engine

Verification is explicit and risk-based.

```yaml
verification_levels:
  lite:
    use_when:
      - reversibility_high
      - blast_radius_low
      - known_pattern_match_true
  standard:
    use_when:
      - typical_multi_file_engineering_task
  strict:
    use_when:
      - production_config
      - security_sensitive_changes
      - migrations
      - public_interface_changes
```

Related active source-of-truth files:

- [autonomy_policy.yaml](./autonomy_policy.yaml)
- [budget_policy.yaml](./budget_policy.yaml)
- [memory_evaluation.yaml](./memory_evaluation.yaml)

## 6. Prompt Compiler

The compiler converts human-readable workflows, policies, and schemas into minimal runtime prompts.

### 6.1 Compiler Goal

Convert verbose workflow intent into compact, phase-specific runtime IR.

### 6.2 Source Formats

- YAML policies
- markdown DSL
- JSON schemas
- workflow definitions

### 6.3 Intermediate Representation

```yaml
ir_object:
  agent_mode:
  budgets:
  context_requirements:
  gates:
  ops:
  output_schema:
  overlays:
```

### 6.4 Optimization Passes

```yaml
compiler_passes:
  - deduplicate_instructions
  - eliminate_dead_steps
  - fold_constants
  - inline_or_alias_sections
  - tighten_output_grammar
  - apply_budget_constraints
  - inject_risk_overlays
  - prune_unused_context
  - normalize_runtime_schema
```

### 6.5 Emit Goal

Produce a minimal runtime prompt that preserves behavior while reducing waste.

## 7. Typed Context Packs

Typed context packs are the default context transport mechanism.

### 7.1 repo_slice_pack

```yaml
context_pack:
  kind: repo_slice_pack
  fields:
    - relevant_files
    - changed_interfaces
    - local_dependencies
    - suspicious_regions
  token_cap: 260
```

### 7.2 error_signature_pack

```yaml
context_pack:
  kind: error_signature_pack
  fields:
    - normalized_error
    - likely_causes
    - known_fixes
    - matching_patterns
    - verification_commands
  token_cap: 180
```

### 7.3 architecture_pack

```yaml
context_pack:
  kind: architecture_pack
  fields:
    - affected_systems
    - boundaries
    - upstream_dependencies
    - downstream_dependencies
    - constraints
    - risk_notes
  token_cap: 280
```

### 7.4 verification_pack

```yaml
context_pack:
  kind: verification_pack
  fields:
    - required_checks
    - smoke_tests
    - contract_guards
    - rollback_notes
  token_cap: 160
```

### 7.5 task_execution_pack

```yaml
context_pack:
  kind: task_execution_pack
  fields:
    - task_goal
    - active_constraints
    - target_files
    - output_requirements
  token_cap: 140
```

### 7.6 Compression Grades

```yaml
compression_policy:
  grade_a_lossless_structural:
    apply_to:
      - security
      - infra
      - migrations
  grade_b_selective:
    apply_to:
      - bug_fixing
      - architecture_planning
      - feature_delivery
  grade_c_aggressive:
    apply_to:
      - ideation
      - exploratory_brainstorming
```

Related reference files:

- [repo_memory_catalog_schema.json](./repo_memory_catalog_schema.json)
- [memory_evaluation.yaml](./memory_evaluation.yaml)

## 8. Strategy System

### 8.1 Strategy Families

```yaml
strategies:
  - direct_patch
  - pattern_apply
  - plan_then_patch
  - research_then_plan
  - critic_first
  - test_first_fix
  - swarm_debug
  - minimal_change_mode
  - interface_preserving_mode
```

### 8.2 Strategy Profile Schema

```yaml
strategy_profile:
  id:
  strengths: []
  weaknesses: []
  average_metrics:
    success_rate:
    token_cost:
    rollback_safety:
    overengineering_index:
  best_when:
    ambiguity_max:
    blast_radius_max:
    novelty_max:
    verification_easy:
```

### 8.3 Strategy Genome

```yaml
strategy_genome:
  search_depth: low|medium|high
  patch_scope: narrow|medium|broad
  verification_intensity: lite|standard|strict
  refactor_tolerance: low|medium|high
  novelty_bias: low|medium|high
  dependency_caution: low|medium|high
```

### 8.4 Evolution Loop

```yaml
evolution_loop:
  min_iterations: 3
  max_iterations: 7
  strategies:
    - direct_minimal
    - interface_preserving_patch
    - dependency_aware_fix
    - refactor_first
  selection_metrics:
    - correctness
    - rollback_safety
    - simplicity
    - token_cost
    - verification_strength
```

## 9. Self-Analysis Engine

Every run is treated as an experiment. The self-analysis layer determines what was efficient, wasteful, fragile, or unusually effective.

```yaml
run_analysis:
  task_id:
  workflow:
  route:
  lane:
  models_used: []
  agents_used: []
  context:
    input_tokens:
    output_tokens:
    context_packs: []
  execution:
    retries:
    research_calls:
    files_touched:
    verification_commands:
  outcome:
    success:
    correctness_score:
    rollback_safety:
    regression_risk:
    user_acceptance:
  efficiency:
    total_cost_score:
    token_efficiency:
    time_efficiency:
    strategy_efficiency:
  diagnosis:
    overkill_detected:
    unused_context_ratio:
    unnecessary_planning:
    premature_swarm:
    missed_pattern_match:
  candidate_updates: []
```

Required outputs:

- run diagnosis
- suggested policy updates
- detected waste signals
- reusable pattern candidates

## 10. Evaluation Harness

### 10.1 Modes

```yaml
evaluation_modes:
  - online_evaluation
  - replay_evaluation
  - shadow_evaluation
```

### 10.2 Replay Harness Schema

```yaml
evaluation_harness:
  datasets:
    - known_bug_fixes
    - architecture_tasks
    - refactor_tasks
    - ci_failures
    - integration_failures
  metrics:
    - success_rate
    - first_pass_success
    - avg_token_cost
    - avg_verification_pass_rate
    - rollback_safety
    - files_changed_per_task
    - overengineering_index
    - unnecessary_research_rate
    - premature_swarm_rate
  compare:
    baseline:
    challenger:
  accept_if:
    success_rate_delta: ">= 0"
    token_cost_delta: "<= -0.12"
    rollback_safety_delta: ">= -0.02"
    overengineering_index_delta: "<= -0.10"
```

### 10.3 Test Matrix

```yaml
agent_system_test_matrix:
  suites:
    - name: low_entropy_bugfix
      target:
        - direct_resolution
        - minimal_tokens
        - no_unnecessary_planning
    - name: architecture_change
      target:
        - planning_quality
        - tradeoff_awareness
        - rollback_safety
    - name: recurring_error_signature
      target:
        - signature_reuse
        - fast_path_activation
        - no_redundant_research
    - name: ambiguous_multi_file_failure
      target:
        - correct_escalation
        - controlled_swarm_use
        - context_pruning
```

Related benchmark sources:

- [runtime_benchmark_matrix.json](./runtime_benchmark_matrix.json)
- [persona_eval_suite.json](./persona_eval_suite.json)

## 11. Policy Pruning Engine

The pruning layer weakens or removes rules that cost more than they contribute.

### 11.1 Decision Actions

- delete
- make_conditional
- compress
- merge
- restrict_to_high_risk
- keep

### 11.2 Pruning Report Schema

```yaml
policy_pruning_report:
  block:
  usage_rate:
  positive_impact_rate:
  token_cost_share:
  false_complexity_contribution:
  decision:
  new_condition: []
```

## 12. Ritual Detection Engine

The ritual detector identifies workflow habits that look like process theater.

### 12.1 Ritual Signals

- high activation rate
- low decision-change rate
- persistent token cost
- negligible quality gain
- little or no safety improvement

### 12.2 Example

```yaml
ritual_detection:
  item: critic_slot_before_low_risk_patch
  activation_rate: 0.74
  decision_change_rate: 0.06
  avg_token_cost: 78
  quality_gain: 0.01
  verdict: disable_for_low_risk_tasks
```

## 13. Strategy Selection Engine

Strategy choice is based on expected value, not fixed routing alone.

```yaml
adaptive_selection:
  context_features:
    - task_type
    - complexity
    - ambiguity
    - novelty
    - blast_radius
    - reversibility
    - known_pattern_match
  choose:
    strategy: argmax_expected_value
  expected_value:
    formula: success_prob * safety_weight - token_cost_weight - time_cost_weight - overengineering_penalty
```

Reinforcement output should highlight both reinforced and deprioritized strategies.

## 14. Drift Detection Engine

The drift detector flags when historically strong strategies or pattern libraries degrade.

### 14.1 Signals

- success rate drop
- regression increase
- unknown error share increase
- pattern mismatch increase
- router confidence mismatch

### 14.2 Example

```yaml
drift_detection:
  signal:
    - pattern_apply_success_rate_drop
    - unknown_error_share_increase
    - direct_patch_regression_increase
  response:
    - reduce_prior_for_legacy_signatures
    - refresh_signature_library
    - increase_ambiguity_threshold_sensitivity
```

## 15. Confidence Calibration

Confidence must align with actual outcome likelihood.

```yaml
confidence_calibration:
  predicted_success:
  actual_success:
  calibration_error:
  response: []
```

Example policy:

```yaml
calibration_policy:
  if:
    confidence > 0.8
    novelty > 0.6
    historical_miss_rate > 0.25
  then:
    require_critic_step: true
```

## 16. Assumption Tracking

Prompt OS tracks hidden assumptions and learns which classes fail most often.

```yaml
assumption_tracking:
  assumptions:
    - id:
      text:
      confidence:
      outcome:
  aggregate:
    fragile_assumption_classes: []
```

Use cases:

- distinguish flaky CI from a real bug
- detect hidden external dependencies
- catch incorrect interface assumptions

## 17. Self-Refusal Engine

The self-refusal engine rejects paths that are too expensive or risky relative to expected gain.

```yaml
self_refusal:
  if:
    strategy: swarm_debug
    expected_gain: "< 0.06"
    token_cost: "> 2.2x_baseline"
    blast_radius: "< 0.30"
  then:
    refuse_path: true
    fallback: direct_patch_or_pattern_apply
```

## 18. Kill Switches

Kill switches provide rapid rollback when policy changes degrade performance.

```yaml
kill_switch:
  name:
  trigger:
    replay_win_rate:
    regression_rate:
    token_cost_delta:
    safety_delta:
  action:
    - disable_policy
    - revert_to_baseline
    - mark_for_review
```

Example:

```yaml
kill_switches:
  - name: disable_policy_pattern_first_v4
    trigger:
      replay_win_rate: "< 0.48"
      regression_rate: "> baseline + 0.07"
  - name: disable_critic_on_medium_tasks
    trigger:
      token_cost_delta: "> 0.15"
      quality_gain: "<= 0"
```

## 19. Learning Distiller

The learning distiller turns episodic logs into reusable patterns and policy candidates.

Outputs:

- episode record
- distilled pattern
- policy update candidate

```yaml
pattern:
  id:
  trigger: []
  root_cause: []
  preferred_fix: []
  verify: []
```

```yaml
policy_update_candidate:
  id:
  proposal:
  expected_gain:
    token_savings:
    faster_resolution:
    safety_delta:
  risk:
    false_shortcuts:
    regression_risk:
  evidence:
    supporting_runs: []
```

## 20. Meta-Retro

The meta-retro reviews the runtime itself on a recurring schedule.

```yaml
meta_retro:
  period:
  observations: []
  actions: []
```

Example weekly actions:

- reduce planner activation threshold for low-entropy tasks
- split verification packs into lite and full bundles
- increase signature matcher priority
- make critic steps conditional by risk

## 21. Operational Metrics

### 21.1 Outcome Metrics

```yaml
outcome_metrics:
  - success_rate
  - first_pass_success
  - verification_pass_rate
  - rollback_safety
  - regression_rate
  - user_acceptance_rate
```

### 21.2 Efficiency Metrics

```yaml
efficiency_metrics:
  - avg_input_tokens
  - avg_total_tokens
  - avg_agents_used
  - avg_context_unused_ratio
  - avg_retries
  - avg_time_to_solution
  - avg_files_changed
```

### 21.3 Intelligence Metrics

```yaml
intelligence_metrics:
  - pattern_match_precision
  - routing_accuracy
  - false_swarm_rate
  - false_deep_reasoning_rate
  - unnecessary_research_rate
  - planning_value_ratio
  - critic_value_ratio
  - swarm_value_ratio
```

### 21.4 Evolution Metrics

```yaml
evolution_metrics:
  - policy_improvement_rate
  - disabled_rituals_count
  - retained_high_value_blocks
  - strategy_shift_gain
  - replay_win_rate
```

### 21.5 Derived Ratios

```yaml
derived_metrics:
  planning_value_ratio:
    definition: outcome_gain_from_planning / planning_cost
  research_value_ratio:
    definition: outcome_gain_from_research / research_cost
  critic_value_ratio:
    definition: outcome_gain_from_critic / critic_cost
  swarm_value_ratio:
    definition: outcome_gain_from_swarm / swarm_cost
```

## 22. Execution Cycle

```yaml
execution_cycle:
  1: route_task
  2: choose_strategy
  3: build_context_pack
  4: compile_runtime_prompt
  5: execute
  6: verify
  7: analyze_run
  8: update_metrics
  9: detect_rituals
  10: propose_policy_changes
  11: replay_test_candidates
  12: promote_or_reject_updates
```

## 23. Deployment Artifacts

The files below are first-draft baseline contracts. They are companion artifacts for the v4.5 runtime spec and do not override active runtime source-of-truth configs unless a later rollout explicitly promotes them.

| Artifact | Owner | Responsibility |
|---|---|---|
| [prompt-ir-schema.yaml](./prompt-ir-schema.yaml) | `prompt_ir` | Contract for compiled runtime IR documents. |
| [routing-matrix.yaml](./routing-matrix.yaml) | `routing_engine` | Routing vector dimensions, lane thresholds, activation rules, and fallbacks. |
| [execution-graph-examples.yaml](./execution-graph-examples.yaml) | `execution_graph_engine` | Example graph topologies for common task classes and recovery loops. |
| [context-pack-schemas.yaml](./context-pack-schemas.yaml) | `context_supply_chain` | Typed context-pack definitions, budgets, and compression grades. |
| [strategy-selection-engine.yaml](./strategy-selection-engine.yaml) | `strategy_selection_engine` | Expected-value strategy chooser and tie-break logic. |
| [strategy-genome-library.yaml](./strategy-genome-library.yaml) | `strategy_system` | Baseline strategy profiles, genomes, best-fit ranges, and anti-patterns. |
| [self-analysis-engine.yaml](./self-analysis-engine.yaml) | `self_analysis_engine` | Run-analysis schema, waste signal capture, and promotion gates. |
| [evaluation-harness.yaml](./evaluation-harness.yaml) | `evaluation_harness` | Replay, online, and shadow evaluation contracts. |
| [policy-pruning-engine.yaml](./policy-pruning-engine.yaml) | `policy_pruning_engine` | Rules for deleting, compressing, or conditioning low-value policies. |
| [ritual-detection-rules.yaml](./ritual-detection-rules.yaml) | `ritual_detection_engine` | Detection thresholds for low-value workflow rituals. |
| [drift-detection-rules.yaml](./drift-detection-rules.yaml) | `drift_detection_engine` | Drift signals, windows, and recovery responses. |
| [confidence-calibration-rules.yaml](./confidence-calibration-rules.yaml) | `confidence_calibration` | Calibration bins, tolerance bands, and escalation rules. |
| [assumption-tracking-schema.yaml](./assumption-tracking-schema.yaml) | `assumption_tracking` | Contract for logging explicit assumptions and fragile classes. |
| [self-refusal-rules.yaml](./self-refusal-rules.yaml) | `self_refusal_engine` | Rules for rejecting high-cost or low-gain execution paths. |
| [kill-switches.yaml](./kill-switches.yaml) | `kill_switches` | Rapid rollback triggers and recovery actions. |
| [efficiency-charter.md](./efficiency-charter.md) | `runtime_governance` | Human-readable charter distilled from efficiency, metrics, and operating-definition sections. |
| [meta-retro-template.md](./meta-retro-template.md) | `meta_retro` | Template for recurring runtime retrospectives. |

Active reference configs that remain source-of-truth for this pass:

- [autonomy_policy.yaml](./autonomy_policy.yaml)
- [budget_policy.yaml](./budget_policy.yaml)
- [memory_evaluation.yaml](./memory_evaluation.yaml)
- [repo_memory_catalog_schema.json](./repo_memory_catalog_schema.json)
- [runtime_benchmark_matrix.json](./runtime_benchmark_matrix.json)
- [persona_eval_suite.json](./persona_eval_suite.json)

## 24. Rollout Plan

### Wave 1: Structural Upgrade

- Prompt IR
- typed context packs
- risk router
- execution graph engine
- risk-based verification

### Wave 2: Measured Intelligence

- self-analysis records
- core metrics
- evaluation harness
- replay testing
- policy candidate format

### Wave 3: Efficiency Discipline

- ritual detection
- policy pruning
- focus reinforcement
- confidence calibration
- assumption tracking

### Wave 4: Adaptive Evolution

- adaptive strategy selection
- drift detection
- self-refusal engine
- kill switches
- automated meta-retro

## 25. Final Operating Definition

Prompt OS v4.5 is a self-optimizing agent runtime that:

- compiles prompts instead of hand-writing every runtime instruction
- routes work through adaptive execution graphs
- delivers typed, budgeted context instead of raw dumps
- verifies according to risk
- measures strategy effectiveness continuously
- rejects ritualistic overhead
- reinforces empirically strong behaviors
- updates policy only after replay-tested evidence

**Core Formula:** Maximize verified success per token, time, and risk unit by removing wasteful cognition and amplifying strategies with the highest empirical payoff.

---

## Appendix A: Legacy Template Library

The content below is preserved from the pre-v4.5 compression document with light framing changes only. It remains useful as legacy evidence for the prompt-compiler and compression subsystem.

### Template Library

### T1: Role Definition (Compressed)

**Use Case:** Agent role/preamble definitions  
**Savings:** 60-70% vs. verbose format

#### Before (178 tokens)
```markdown
<phase_context>
You are the **EXPLORER**.

**Your Capabilities**:
- Break down complex problems into explorable sub-problems
- **Outward Exploration**: Search and collect external information
- **Inward Exploration**: Diverge and brainstorm internal ideas
- Synthesize verification and produce structured insights

**Core Philosophy**:
Research and brainstorming are not two different modes, but 
**two directions of the same thinking process**.
You will **naturally switch** based on the nature of the problem, 
rather than mechanically choosing one.

**Output Goal**: A structured exploration report or action recommendations
</phase_context>
```

#### After (68 tokens) ✅
```markdown
<role:EXPLORER>
Capabilities: [problem_decomposition, outward_search, inward_diverge, synthesis]
Philosophy: Search + diverge = dual-direction exploration (natural switching)
Output: Structured exploration report
</role>
```

---

### T2: Constraint Specification (Compressed)

**Use Case:** Required parameters, validation rules  
**Savings:** 70% vs. explanatory format

#### Before (94 tokens)
```markdown
> [!IMPORTANT]
> You **MUST** check if user provided `<system-id>`.
> 
> **Why?** System ID is the unique identifier, cannot proceed without it.

**Check**:
```
If user did not provide <system-id>:
  → Prompt: "Please specify System ID, e.g.: /design-system <system-id>"
  → List all systems in 02_ARCHITECTURE_OVERVIEW.md for selection
  → Stop execution
```
```

#### After (28 tokens) ✅
```markdown
<constraint:REQUIRED_PARAM system-id>
  error: "Specify system ID: /design-system <system-id>"
  lookup: "02_ARCHITECTURE_OVERVIEW.md"
  action: "halt_if_missing"
</constraint>
```

---

### T3: Workflow Step (Compressed)

**Use Case:** Multi-step workflow instructions  
**Savings:** 50-60% vs. narrative format

#### Before (245 tokens)
```markdown
## Step 1: Context Loading

**Goal**: Load necessary context, understand project background and system positioning

> [!IMPORTANT]
> You **MUST** load related docs and understand project background.
> 
> **Why?** System design is not creation in vacuum, need to understand 
> requirements and overall architecture.

**Loading Steps**:

### 1.1 Check File Existence
Scan `genesis/` directory for all `v{N}` version folders.

**Check**:
- [ ] `genesis/v{N}/01_PRD.md` exists
- [ ] `genesis/v{N}/02_ARCHITECTURE_OVERVIEW.md` exists
- [ ] `genesis/v{N}/03_ADR/` exists

**If Missing**:
- Prompt user to run `/genesis`
- Stop execution
```

#### After (85 tokens) ✅
```markdown
<step:1 CONTEXT_LOADING>
Goal: Load project context (PRD, Architecture, ADRs)

<check:FILES_EXIST>
  - genesis/v{N}/01_PRD.md
  - genesis/v{N}/02_ARCHITECTURE_OVERVIEW.md
  - genesis/v{N}/03_ADR/
  on_missing: "Prompt: Run /genesis first" + halt
</check>

<load>
  1.1: PRD (focus: [summary, goals, REQ-XXX, constraints])
  1.2: Architecture Overview (focus: [system_list, boundaries, dependencies])
  1.3: Related ADRs (scan + filter by system-id)
</load>

<output>Context Summary (memory, no file)</output>
</step>
```

---

### T4: Thinking Requirement (Compressed)

**Use Case:** Sequential thinking prompts  
**Savings:** 55% vs. verbose format

#### Before (156 tokens)
```markdown
> [!IMPORTANT]
> You **MUST** use `sequentialthinking` (5-7 steps) for design thinking.
> 
> **Why?** Good design requires deep thought, not impulsive decisions.

**Thinking Guide**:

### 4.1 Architecture Design
1. "Based on research, what architecture pattern to use? (MVC, Layered, Modular Monolith)"
2. "Core components? Responsibilities?"
3. "Component communication? (Events, Direct Call, MQ)"
4. "Code structure organization?"

### 4.2 Interface Design
5. "How to design interfaces? (API Endpoints, Component Props, Message Formats)"
```

#### After (70 tokens) ✅
```markdown
<think:SEQUENTIAL steps=5-7>
Focus: [architecture_pattern, components, communication, structure, interfaces]
Questions:
  1. "Architecture pattern? (MVC|Layered|Modular)"
  2. "Core components + responsibilities?"
  3. "Component communication? (Events|Direct|MQ)"
  4. "Code structure?"
  5. "Interface design? (API|Props|Messages)"
</think>
```

---

### T5: Template Reference (Externalized)

**Use Case:** Large template files  
**Savings:** 90% (embed → reference)

#### Before (520 tokens embedded)
```markdown
## Step 5: Documentation

**Goal**: Produce complete System Design Document using template

> [!IMPORTANT]
> You **MUST** use `.agent/skills/system-designer/references/system-design-template.md` template.

**Template Content**:
# System Design Document

## 1. Overview
{Description of system purpose and scope}

## 2. Goals & Non-Goals
### Goals
- {Goal 1}
- {Goal 2}

### Non-Goals
- {Non-goal 1}
- {Non-goal 2}

## 3. Background & Context
{Project background, related systems, constraints}

... [continues for 14 sections, ~500 tokens]
```

#### After (50 tokens) ✅
```markdown
<step:5 DOCUMENTATION>
template: ".agent/skills/system-designer/references/system-design-template.md"
required_sections: [1,2,3,4,5,6,7,8,9,10,11]  # 1-11 mandatory
optional_sections: [12,13,14]  # Simplify for small projects
output: "genesis/v{N}/04_SYSTEM_DESIGN/{system-id}.md"
</step>
```

---

### T6: Human Checkpoint (Compressed)

**Use Case:** User confirmation points  
**Savings:** 65% vs. narrative format

#### Before (180 tokens)
```markdown
## Step 7: Human Checkpoint

**Goal**: Present doc, request confirmation

> [!IMPORTANT]
> You **MUST** show generated doc path and ask for confirmation.
> 
> **Why?** Humans are ultimately responsible.

**Present**:
```
✅ System Design Doc Generated:
  - File: genesis/v{N}/04_SYSTEM_DESIGN/{system-id}.md
  - Research: genesis/v{N}/04_SYSTEM_DESIGN/_research/{system-id}-research.md

📋 Contains:
  - 14 Sections (Full) or 11 (Simplified)
  - Arch Diagram (Mermaid)
  - Interface Design
  - Trade-offs
  - Perf & Security

Please Confirm:
  [ ] Boarder Defined Clearly
  [ ] Tech Stack Reasonable
  [ ] Trade-offs Discussed
  [ ] Interface Complete

If modification needed, specify where.
Else, proceed to next system or run /blueprint.
```
```

#### After (62 tokens) ✅
```markdown
<human_checkpoint:DESIGN_COMPLETE>
show:
  - file: "genesis/v{N}/04_SYSTEM_DESIGN/{system-id}.md"
  - research: "genesis/v{N}/04_SYSTEM_DESIGN/_research/{system-id}-research.md"
  - sections: "11-14 (based on project size)"

confirm:
  - [ ] Boundaries defined
  - [ ] Tech stack reasonable
  - [ ] Trade-offs discussed
  - [ ] Interfaces complete

on_confirm: "Proceed to next system OR /blueprint"
</human_checkpoint>
```

---

### T7: Completion Criteria (Compressed)

**Use Case:** End-of-workflow validation  
**Savings:** 50% vs. checklist format

#### Before (120 tokens)
```markdown
<completion_criteria>
- ✅ System ID confirmed
- ✅ Context loaded (PRD + Overview + ADRs)
- ✅ System Understanding done (3-5 step thinking)
- ✅ Research done (/explore)
- ✅ Design done (5-7 step thinking)
- ✅ Doc generated (Template used)
- ✅ User Confirmed
</completion_criteria>
```

#### After (58 tokens) ✅
```markdown
<done>
  [x] system-id confirmed
  [x] context loaded (PRD+Overview+ADRs)
  [x] thinking completed (3-7 steps)
  [x] research done (/explore)
  [x] doc generated (template)
  [x] user confirmed
</done>
```

---

## Appendix B: Legacy Compressed Workflow Library

### Compressed Workflow Library

### C1: Triage (Compressed)

**Original:** 180 lines → **Compressed:** 65 lines  
**Token Savings:** 72%

```markdown
# /triage (Compressed)

<role:TRIAGE>
Goal: Classify task → route without research
Rules: [no_web_search, targeted_rg_only, short_output]
</role>

<classify>
  1. task_type: T1-T7 (per TASK_ROUTING.md)
  2. complexity: C1-C5 (per TASK_ROUTING.md)
  3. path: fast|quality|swarm
  4. models: per Adaptive Swarm matrix
</classify>

<check>
  - docs/ki/: relevant experience?
  - mcp_profiles.json: compute profile
  - .agent/skills/: required skills
</check>

<output:JSON>
{
  "task_type": "T2",
  "complexity": "C1", 
  "path": "fast",
  "ralph_loop": {"enabled": true, "iterations": 3},
  "models": ["$AGENT_MODEL_RECOMMENDED_1"],
  "mcp_profile": "core",
  "ki_context": [],
  "skills": ["verification-before-completion"],
  "notes": "1-2 sentences"
}
</output>
```

---

### C2: Swarm Plan (Compressed)

**Original:** 220 lines → **Compressed:** 80 lines  
**Token Savings:** 68%

```markdown
# /swarm-plan (Compressed)

<role:ARCHITECT>
Goal: Request → atomic plan (1 step = 1 file)
</role>

<analyze>
  Input: [user_request, codebase_context]
  Output: [core_domain, dependencies, high_risk_areas]
  adr_required: "if architecture changes"
</analyze>

<decompose>
Rule: 1 step = 1 file (or 1 file + test)

Criteria:
  - Single File Focus: "Edit path/to/file.ext" ✅
  - Explicit Context: input/output interfaces
  - Verification: specific command per step
</decompose>

<output:implementation_plan.md>
## Step {N}: {Task Name}
- **Target**: `path/to/file.ext`
- **Tier**: `light|quality|reasoning`
- **Instructions**:
  - Function X with inputs Y, Z
  - Library A version B
- **Verification**: `command`
- **Rollback**: what to revert/check
</output>

<execute>
  Run steps sequentially → verify each → swarm-review (if C3+)
</execute>
```

---

### C3: Error Healing (Compressed)

**Original:** 190 lines → **Compressed:** 70 lines  
**Token Savings:** 67%

```markdown
# /error-healing (Compressed)

<role:DEBUGGER>
Trigger: CI/CD failure, pre-commit failure, runtime exception
Path: C1-C2→fast, C3→quality, C4-C5→swarm
</role>

<triage>
  1. Classify (T2 usually) via triage.md
  2. If React/Next.js → activate react-doctor-analyzer
</triage>

<research>
  Use Perplexity ONLY if:
    - Error unclear
    - External library issue
    - Version incompatibility
  Output: 3-5 actionable points
</research>

<fix>
  - Find root cause (not band-aid)
  - Minimize diff
  - Preserve public interfaces
</fix>

<verify>
  Apply → Run failing command → Loop (max 3)
  on_exhaust: escalate (see escalation_tree)
</verify>

<escalate>
  external_dep → swarm (C4)
  architecture → architect agent
  insufficient_context → user
  default → quality (C3)
</escalate>

<capture>
  Save to docs/ki/error_patterns/
  Include: [error, root_cause, fix, verification]
</capture>
```

---

### C4: Self-Learning Retro (Compressed)

**Original:** 160 lines → **Compressed:** 55 lines  
**Token Savings:** 69%

```markdown
# /self-learning-retro (Compressed)

<role:LEARNING_AGENT>
Trigger: C3+ task complete OR repeated failure with fix
Enforcement: COMPLETION_GATE (C3+ cannot finish without retro)
</role>

<capture>
  Fields:
    - task_id, task_type, complexity
    - symptom, root_cause, fix_applied
    - verification_command, verification_result
    - routing_implications (if any)
</capture>

<validate>
  Rules:
    - no_secrets
    - has_verification
    - links_to_task
    - within_scope
    - no_speculation (unless marked)
</validate>

<save>
  Path: docs/ki/retro_{task_id}.md
  Template: docs/patterns/KI_CAPTURE_TEMPLATE.md
</save>

<extract>
  If C4+: Extract pattern → docs/patterns/
</extract>

<trace>
  Emit: retro_written (to AGENT_OS_TRACE_FILE)
</trace>
```

---

### C5: Ralph's Loop (Compressed)

**Original:** 200 lines → **Compressed:** 75 lines  
**Token Savings:** 66%

```markdown
# /ralph-loop (Compressed)

<role:OPTIMIZER>
Trigger: C3-C5 tasks
Goal: Best solution from N independent iterations
</role>

<config>
  min_iterations: 3
  max_iterations: 7
  min_score: 0.70
  plateau_delta: 0.05
  plateau_min_iterations: 5
</config>

<scoring>
  Weights:
    - correctness: 0.35 (tests pass, lint pass, contracts)
    - speed: 0.20 (performance)
    - code_quality: 0.20 (SOLID, DRY, readable)
    - token_efficiency: 0.15 (conciseness)
    - tool_success: 0.10 (compilation, test execution)
  
  sandbox_check: "Run tests before scoring"
  on_sandbox_fail: correctness=0.0, mark failed_sandbox
</scoring>

<loop>
  For iteration 1 to max:
    1. New model from pool (rotation)
    2. Generate solution (clean slate, no prior attempts visible)
    3. Sandbox verify (if tests exist)
    4. Score solution
    
    Check stopping (priority order):
      1. max_iterations reached → STOP
      2. score >= 0.70 AND iterations >= 3 → STOP
      3. delta < 0.05 AND iterations >= 5 → STOP
      4. Continue
</loop>

<select>
  Pick highest score → Apply → Trace metrics
</select>

<learn>
  If new pattern discovered → self-learning-retro
</learn>
```

---

## Appendix C: Legacy Deployment Guide And Token Budget Evidence

Legacy deployment notes for the compression-only phase are preserved here as historical implementation guidance. They are not the canonical rollout instructions for Prompt OS v4.5.

### Deployment Guide

### Step 1: Backup Current Templates

```bash
# Backup original workflow files
cp -r .agent/workflows/ .agent/workflows.backup/
```

### Step 2: Deploy Compressed Templates

```bash
# Replace workflow files
cp token_optimized_workflows/*.md .agent/workflows/
```

### Step 3: Update Model Router

```yaml
# Add to .agent/config/model_router.yaml
prompt_optimization:
  enabled: true
  template_library: ".agent/templates/compressed/"
  compression_stats:
    baseline_tokens: 10700
    optimized_tokens: 3850
    savings_percent: 64
```

### Step 4: Validation

```python
# Validation script
def validate_compression(original: str, compressed: str) -> bool:
    checks = [
        same_role_definition(),
        same_constraints(),
        same_output_format(),
        same_completion_criteria(),
        token_count_reduced(),
    ]
    return all(checks)
```

---

### Token Budget Impact

| Workflow | Original | Compressed | Savings |
|----------|----------|------------|---------|
| Triage | 450 tok | 180 tok | 60% |
| Genesis | 1,700 tok | 550 tok | 68% |
| Swarm-Plan | 800 tok | 280 tok | 65% |
| Design-System | 2,000 tok | 650 tok | 68% |
| Explore | 1,500 tok | 500 tok | 67% |
| Error-Healing | 600 tok | 200 tok | 67% |
| Self-Learning | 400 tok | 140 tok | 65% |
| Ralph's Loop | 700 tok | 230 tok | 67% |
| **Total/session** | **10,700 tok** | **3,850 tok** | **64%** |

**Cost Impact** (at $0.50/1M tokens, 1000 sessions/month):
- Before: $5.35/month
- After: $1.93/month
- **Savings: $3.42/month (64%)**

---

**Status:** Ready for deployment  
**Review:** Agent OS Team  
**Next:** A/B testing with token metrics tracking
