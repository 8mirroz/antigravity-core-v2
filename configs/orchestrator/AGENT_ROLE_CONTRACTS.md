# Agent Role Contract Specifications
# Version: 3.0.0
# REFERENCE DOC — not source of truth.
# Source of truth: configs/orchestrator/role_contracts/*.yaml
# This document provides human-readable overview and integration guide.
# In case of conflict, the individual YAML files win.

**Status:** Reference  
**SoT:** `configs/orchestrator/role_contracts/`

---

## Overview

Role contracts define explicit boundaries for all agent types: responsibilities, forbidden actions, handoff triggers, escalation paths, and quality gates. They eliminate role bleed and establish clear execution contracts.

---

## Role Summary (v3.0.0)

| Role | Complexity Scope | Concurrency | Isolation | Escalation |
|------|-----------------|-------------|-----------|------------|
| Orchestrator | C1-C5 | 1 | Global | council |
| Routine Worker | C1-C2 | 5 | Ephemeral | engineer |
| Engineer | C2-C4 | 3 | Workspace | architect |
| Design Lead | C2-C4 | 2 | Workspace | architect |
| Reviewer | C3-C5 | 2 | Read-Only | council |
| Architect | C4-C5 | 1 | Strict | council |
| Council | C5 | 1 | Strict | user |

---

## Role Contract Schema (v3.0)

```yaml
role: "string"
version: "3.0.0"
complexity_scope: ["C1".."C5"]
concurrency_limit: number
context_isolation_policy: "strict | workspace_local | ephemeral_read_only"
model_alias: "$ALIAS_FROM_MODELS_YAML"
fallback_model: "$ALIAS_FROM_MODELS_YAML"
runtime_hint: "agent_os_python | hermes | claw_code | mlx_lm"

responsibilities:
  - "list of owned tasks/decisions"

forbidden_from:
  - "tasks/decisions explicitly out of scope"

handoff_triggers:
  - condition: "string"
    target: "role_name"
    contract_template: ".agent/contracts/path.md"

escalation_path: "role_name"

constraints:
  token_budget: number
  max_tool_calls: number
  max_files_modified: number

quality_gates:
  - "list of required checks before completion"
  - "Drift validation passed: [config_source]"
```

---

## Handoff Contract Template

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
**Explanation:** {detailed explanation}

## Required Action
{specific action needed from receiving role}

## Constraints
- Token budget: {X}
- Dependencies: {list}
- Rollback Path: {mandatory_rollback_instructions}

## Acceptance Criteria
- [ ] {criterion 1}
- [ ] {criterion 2}
- [ ] Drift audit clean

**Acknowledgment Required:** Yes
**Timeout:** 10 minutes
**Escalation Path:** {path}
```

---

## Role Conflict Resolution Matrix

| Conflict Type | Severity | Resolution |
|--------------|----------|------------|
| Responsibility overlap | Medium | Clarify boundaries in contract |
| Forbidden action attempted | High | Block + escalate to orchestrator |
| Handoff cycle detected | Critical | Break cycle, escalate to council |
| Concurrency limit reached | Low | Queue task or escalate |
| Quality gate: Drift detected | High | Mark failed + rollback required |

---

## Success Metrics

| Metric | Target |
|--------|--------|
| Handoff success rate | > 97% |
| Drift violation rate | < 0.5% |
| Role conflict incidents | < 2/month |
| Reviewer overload | Low (max 2 concurrent) |
