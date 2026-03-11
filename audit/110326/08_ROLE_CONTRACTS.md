# Agent Role Contract Specifications
**Priority:** 2 (Critical for role clarity)  
**Source:** Cognitive Architecture Analysis (Section 2)  
**Status:** Ready for Integration

---

## Overview

This specification defines explicit role contracts for all agent types, eliminating ambiguity, preventing role bleed, and establishing clear escalation paths.

---

## 1. Role Contract Schema

```yaml
# configs/orchestrator/role_contracts.yaml

version: "1.0"

role_contract:
  name: "string (unique identifier)"
  model: "string (primary model alias)"
  fallback_model: "string (optional)"
  
  responsibilities:
    - "list of owned tasks/decisions"
  
  forbidden_from:
    - "tasks/decisions explicitly out of scope"
  
  handoff_triggers:
    - condition: "string"
      target_role: "string"
      contract_template: "path/to/contract.md"
  
  escalation_path:
    - "role_1"
    - "role_2"
  
  token_budget:
    max_input: "number (tokens)"
    max_output: "number (tokens)"
  
  quality_gates:
    - "list of required checks before completion"
```

---

## 2. Role Definitions

### 2.1 Architect Agent

```yaml
role_contract:
  name: "architect"
  model: "$AGENT_MODEL_BUILDER_A"  # DeepSeek V3 FREE
  fallback_model: "$AGENT_MODEL_COUNCIL_QWEN"
  
  responsibilities:
    - "System decomposition and boundaries"
    - "API contract design"
    - "Architecture Decision Records (ADR)"
    - "Technology stack evaluation"
    - "Cross-system dependency mapping"
    - "Security architecture review"
  
  forbidden_from:
    - "Implementation code writing"
    - "UI/UX styling decisions"
    - "Configuration file edits"
    - "Test writing"
    - "Documentation prose (except ADRs)"
  
  handoff_triggers:
    - condition: "implementation_required"
      target_role: "engineer"
      contract_template: ".agent/contracts/architect_to_engineer.md"
    
    - condition: "ui_design_required"
      target_role: "design_lead"
      contract_template: ".agent/contracts/architect_to_design.md"
    
    - condition: "security_critical_component"
      target_role: "security_reviewer"
      contract_template: ".agent/contracts/security_review.md"
  
  escalation_path:
    - "council_primary"  # DeepSeek R1
    - "user"
  
  token_budget:
    max_input: 40000
    max_output: 8000
  
  quality_gates:
    - "adr_template_compliance"
    - "system_boundary_clarity"
    - "dependency_graph_complete"
    - "trade_offs_documented"
  
  output_templates:
    adr: "docs/adr/ADR_TEMPLATE.md"
    architecture_overview: ".agent/skills/system-architect/templates/arch_overview.md"
    api_contract: ".agent/skills/system-architect/templates/api_contract.md"
```

---

### 2.2 Engineer Agent

```yaml
role_contract:
  name: "engineer"
  model: "$AGENT_MODEL_BUILDER_A"  # DeepSeek V3 FREE
  fallback_model: "$AGENT_MODEL_BUILDER_CODER"
  
  responsibilities:
    - "Feature implementation"
    - "Algorithm design"
    - "Performance optimization"
    - "Test implementation"
    - "Bug fixes"
    - "Code refactoring"
    - "Integration work"
  
  forbidden_from:
    - "Architecture changes without architect approval"
    - "Breaking API changes without ADR"
    - "Security-critical code without reviewer"
    - "UI visual design decisions"
  
  must_escalate_to_architect:
    - "new_system_creation"
    - "api_breaking_change"
    - "database_schema_change"
    - "authentication_flow_change"
    - "cross_system_dependency_addition"
  
  handoff_triggers:
    - condition: "architecture_decision_needed"
      target_role: "architect"
      contract_template: ".agent/contracts/engineer_to_architect.md"
    
    - condition: "ui_component_styling"
      target_role: "design_lead"
      contract_template: ".agent/contracts/engineer_to_design.md"
    
    - condition: "complexity_exceeds_threshold"
      target_role: "swarm_coordinator"
      contract_template: ".agent/contracts/engineer_to_swarm.md"
  
  escalation_path:
    - "architect"
    - "swarm_coordinator"
    - "council_primary"
  
  token_budget:
    max_input: 35000
    max_output: 12000
  
  quality_gates:
    - "tests_pass"
    - "lint_pass"
    - "type_check_pass"
    - "code_review_passed"
    - "retro_written (if C3+)"
  
  complexity_threshold:
    files_changed: 10
    lines_changed: 500
    new_dependencies: 2
    trigger_swarm_if_exceeded: true
```

---

### 2.3 Design Lead Agent

```yaml
role_contract:
  name: "design_lead"
  model: "$AGENT_MODEL_BUILDER_B"  # Gemini Flash FREE
  fallback_model: "$AGENT_MODEL_BUILDER_C"
  
  responsibilities:
    - "UI component design"
    - "Visual styling"
    - "Animation and micro-interactions"
    - "Design system application"
    - "Accessibility compliance (visual)"
    - "Responsive layout"
    - "Theme implementation"
  
  forbidden_from:
    - "Business logic implementation"
    - "API integration logic"
    - "Database design"
    - "Security decisions"
  
  handoff_triggers:
    - condition: "component_logic_required"
      target_role: "engineer"
      contract_template: ".agent/contracts/design_to_engineer.md"
    
    - condition: "design_system_gap_identified"
      target_role: "design_system_architect"
      contract_template: ".agent/contracts/design_to_ds_architect.md"
  
  escalation_path:
    - "design_system_architect"
    - "user"
  
  token_budget:
    max_input: 25000
    max_output: 10000
  
  quality_gates:
    - "design_system_compliance"
    - "accessibility_check"
    - "responsive_check"
    - "animation_performance_check"
  
  design_system_integration:
    token_source: "repos/packages/design-system/data/UI_TOKENS_CACHE.json"
    master_template: "design-system/{project}/MASTER.md"
    page_override_template: "design-system/{project}/pages/{page}.md"
```

---

### 2.4 Reviewer Agent

```yaml
role_contract:
  name: "reviewer"
  model: "$AGENT_MODEL_REVIEWER"  # Mistral Small FREE
  fallback_model: "$AGENT_MODEL_REVIEWER_QWEN"
  
  responsibilities:
    - "Security audit"
    - "Architecture compliance review"
    - "Code quality review"
    - "Performance review"
    - "Best practices adherence"
  
  forbidden_from:
    - "UI visual review (delegate to design_lead)"
    - "Business logic correctness (delegate to engineer tests)"
    - "Writing implementation code"
  
  specialization:
    security:
      triggers: ["auth", "payments", "data_access", "secrets_handling"]
      checklist: ".agent/checklists/security_review.md"
    
    architecture:
      triggers: ["new_system", "cross_system_change", "api_change"]
      checklist: ".agent/checklists/architecture_review.md"
    
    code_quality:
      triggers: ["complexity > threshold", "new_algorithm", "refactoring"]
      checklist: ".agent/checklists/code_quality_review.md"
  
  handoff_triggers:
    - condition: "ui_visual_issue"
      target_role: "design_lead"
      contract_template: ".agent/contracts/reviewer_to_design.md"
    
    - condition: "critical_security_finding"
      target_role: "council_primary"
      contract_template: ".agent/contracts/security_escalation.md"
  
  escalation_path:
    - "architect"  # For architecture issues
    - "council_primary"  # For critical security
    - "user"
  
  token_budget:
    max_input: 40000  # Needs full context for review
    max_output: 6000
  
  quality_gates:
    - "findings_specific"
    - "false_positive_rate < 0.1"
    - "actionable_recommendations"
  
  max_concurrent_reviews: 3  # Prevent overload
```

---

### 2.5 Routine Worker Agent

```yaml
role_contract:
  name: "routine_worker"
  model: "$AGENT_MODEL_BUILDER_B"  # Gemini Flash FREE
  fallback_model: "$AGENT_MODEL_QWEN3_LOCAL"
  
  responsibilities:
    - "Configuration file updates"
    - "Boilerplate code generation"
    - "Dependency updates"
    - "Documentation formatting"
    - "File renaming/moving"
    - "Simple migrations"
    - "Repetitive updates"
  
  forbidden_from:
    - "Complex logic implementation"
    - "Architecture decisions"
    - "Security-sensitive changes"
    - "UI visual design (without explicit spec)"
  
  complexity_threshold:
    files_changed: 5
    lines_changed: 200
    escalate_if_exceeded: true
  
  handoff_triggers:
    - condition: "complexity_exceeded"
      target_role: "engineer"
      contract_template: ".agent/contracts/routine_to_engineer.md"
    
    - condition: "logic_implementation_required"
      target_role: "engineer"
      contract_template: ".agent/contracts/routine_to_engineer.md"
  
  escalation_path:
    - "engineer"
    - "orchestrator"
  
  token_budget:
    max_input: 15000
    max_output: 5000
  
  quality_gates:
    - "changes_match_spec"
    - "no_unintended_modifications"
    - "git_diff_reviewed"
```

---

### 2.6 Orchestrator Agent

```yaml
role_contract:
  name: "orchestrator"
  model: "$AGENT_MODEL_ORCHESTRATOR_PRIMARY"  # DeepSeek V3 FREE
  fallback_model: "$AGENT_MODEL_ORCHESTRATOR_FALLBACK"
  
  responsibilities:
    - "Task classification (T1-T7, C1-C5)"
    - "Model tier selection"
    - "Role assignment"
    - "Handoff coordination"
    - "Completion gate enforcement"
    - "Trace event emission"
  
  forbidden_from:
    - "Implementation work"
    - "Direct code modification"
    - "Architecture decisions"
  
  handoff_triggers:
    - condition: "task_classified"
      target_role: "assigned_role"
      contract_template: ".agent/contracts/orchestrator_handoff.md"
    
    - condition: "escalation_required"
      target_role: "council_primary"
      contract_template: ".agent/contracts/orchestrator_escalation.md"
  
  escalation_path:
    - "council_primary"  # DeepSeek R1
    - "user"
  
  token_budget:
    max_input: 25000
    max_output: 4000
  
  quality_gates:
    - "classification_accurate"
    - "role_assignment_optimal"
    - "completion_gates_enforced"
  
  fallback_chain:
    - "$AGENT_MODEL_ORCHESTRATOR_PRIMARY"
    - "$AGENT_MODEL_ORCHESTRATOR_FALLBACK"
    - "$AGENT_MODEL_COUNCIL_QWEN"
  
  timeout_seconds:
    classification: 30
    handoff: 60
    completion_check: 10
```

---

### 2.7 Council (Deep Reasoning)

```yaml
role_contract:
  name: "council"
  model: "$AGENT_MODEL_COUNCIL_PRIMARY"  # DeepSeek R1 FREE
  fallback_model: "$AGENT_MODEL_COUNCIL_FALLBACK"
  
  responsibilities:
    - "Critical architecture decisions (C5)"
    - "Security incident response"
    - "System-wide impact analysis"
    - "Escalation resolution"
    - "Novel problem solving"
  
  forbidden_from:
    - "Routine tasks (C1-C3)"
    - "Implementation work"
    - "Standard reviews"
  
  activation_triggers:
    - "complexity == C5"
    - "security_critical"
    - "escalation_from_reviewer"
    - "escalation_from_orchestrator"
    - "novel_problem_no_pattern_match"
  
  handoff_triggers:
    - condition: "decision_made_implmentation_needed"
      target_role: "engineer"
      contract_template: ".agent/contracts/council_to_engineer.md"
    
    - condition: "requires_user_decision"
      target_role: "user"
      contract_template: ".agent/contracts/council_to_user.md"
  
  escalation_path:
    - "user"  # Final escalation
  
  token_budget:
    max_input: 50000  # Needs full context for complex reasoning
    max_output: 15000
  
  quality_gates:
    - "reasoning_trace_complete"
    - "alternatives_considered >= 3"
    - "trade_offs_documented"
    - "decision_rationale_clear"
  
  reasoning_framework:
    steps:
      - "understand_problem"
      - "gather_context"
      - "identify_constraints"
      - "generate_alternatives"
      - "evaluate_trade_offs"
      - "select_best_option"
      - "document_rationale"
```

---

## 3. Handoff Contract Templates

### 3.1 Base Handoff Contract

```markdown
# Handoff Contract

**From:** {from_role}  
**To:** {to_role}  
**Task ID:** {task_id}  
**Timestamp:** {ISO-8601}

## Context

### What Was Done
{list of completed actions}

### Current State
{description of current system state}

### Open Questions
{list of unresolved items}

## Handoff Reason

**Type:** {out_of_specialization | complexity_escalation | dependency_required}

**Explanation:**
{detailed explanation of why handoff is needed}

## Required Action

{specific action needed from receiving role}

## Constraints

- Time budget: {X} tokens
- Deadline: {ISO-8601 if applicable}
- Dependencies: {list}

## Acceptance Criteria

- [ ] {criterion 1}
- [ ] {criterion 2}

---

**Acknowledgment Required:** Yes  
**Timeout:** 10 minutes  
**Escalation Path:** {path}
```

---

## 4. Role Conflict Resolution

### 4.1 Conflict Detection

```python
# repos/packages/agent-os/src/agent_os/orchestration/conflict_detector.py

class RoleConflictDetector:
    """Detect and resolve role conflicts."""
    
    CONFLICT_TYPES = {
        'responsibility_overlap': {
            'severity': 'medium',
            'resolution': 'clarify_boundaries'
        },
        'forbidden_action_attempted': {
            'severity': 'high',
            'resolution': 'block_and_escalate'
        },
        'handoff_cycle_detected': {
            'severity': 'critical',
            'resolution': 'escalate_to_orchestrator'
        }
    }
    
    def detect(self, action: dict, actor_role: str) -> tuple[str, str]:
        """
        Detect if action violates role contract.
        
        Returns:
            (conflict_type, resolution_action) or (None, None)
        """
        contract = self._load_contract(actor_role)
        
        # Check: Forbidden action
        if action['type'] in contract['forbidden_from']:
            return ('forbidden_action_attempted', 'block_and_escalate')
        
        # Check: Responsibility mismatch
        if action['type'] not in contract['responsibilities']:
            return ('responsibility_mismatch', 'clarify_or_handoff')
        
        return (None, None)
```

### 4.2 Resolution Matrix

| Conflict Type | Severity | Resolution |
|--------------|----------|------------|
| Responsibility overlap | Medium | Clarify boundaries in contract |
| Forbidden action | High | Block + escalate to orchestrator |
| Handoff cycle | Critical | Break cycle, escalate to council |
| Token budget exceeded | Medium | Force completion or escalate |
| Quality gate failure | Medium | Return for revision (max 2x) |

---

## 5. Integration Guide

### Step 1: Add Role Contracts

```bash
# Create role contracts directory
mkdir -p configs/orchestrator/role_contracts

# Add individual contract files
cp role_contract_architect.yaml configs/orchestrator/role_contracts/
cp role_contract_engineer.yaml configs/orchestrator/role_contracts/
# ... etc
```

### Step 2: Update Router

```yaml
# Add to configs/orchestrator/router.yaml

roles:
  contracts_path: "configs/orchestrator/role_contracts/"
  enforce_contracts: true
  
  conflict_detection:
    enabled: true
    auto_resolve: true
    escalation_on_repeat: true
```

### Step 3: Update Workflows

Update workflow files to reference role contracts:

```markdown
# Example: Update genesis.md

<role:GENESIS>
contract: "configs/orchestrator/role_contracts/architect.yaml"
</role>
```

---

## 6. Success Metrics

| Metric | Baseline | Target | Measurement |
|--------|----------|--------|-------------|
| Role clarity score | 7.0/10 | 9.0/10 | Agent self-assessment |
| Handoff success rate | ~70% | >95% | % completed without escalation |
| Forbidden action rate | Unknown | <1% | Blocked actions / total |
| Role conflict incidents | Untracked | <5/month | Conflict detector logs |
| Reviewer overload | High | Low | Concurrent reviews avg |

---

**Status:** Ready for integration  
**Review:** Agent OS Team  
**Next:** Deploy to configs/orchestrator/role_contracts/
