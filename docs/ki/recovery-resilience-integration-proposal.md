# Recovery & Resilience Integration Proposal

**Author:** Council Member (System Resilience)
**Date:** 2026-04-08
**Status:** Proposal for review
**Related:** claw-code recovery recipes, Antigravity Core error-healing.md, drift-validator.md

---

## Executive Summary

This proposal integrates claw-code's battle-tested recovery patterns into Antigravity Core's existing error handling infrastructure. The integration centers on three pillars:

1. **A formal task execution state machine** that replaces implicit flow with explicit, observable state transitions
2. **Pre-built recovery recipes** for the top failure patterns (MCP handshake, compile failure, trust prompts, stale branches, prompt misdelivery)
3. **Degraded-mode operation** that keeps the system functional when MCP servers, model providers, or memory retrieval are unavailable

The result is a **self-healing Agent OS** that transitions from "detect-escalate-fix" (current) to "detect-recover-adapt" (proposed), reducing escalation rates by an estimated 40-60% while maintaining all existing guardrails.

---

## 1. Current State Analysis

### What exists today

| Component | Location | Capability | Gap |
|-----------|----------|------------|-----|
| Error Healing | `.agent/workflows/error-healing.md` | Triage -> Research -> Patch -> Verify (max 3 retries) -> Escalate | Retries are generic; no failure-pattern-specific recovery |
| Drift Validator | `.agent/workflows/drift-validator.md` | Read-only config consistency checks | Detects drift but does not auto-repair |
| Escalation Engine | `repos/packages/agent-os/src/agent_os/eggent_escalation.py` | Worker -> Specialist -> Supervisor state machine | Handles *who* escalates, not *how* to recover |
| Runtime Fallback | `repos/packages/agent-os/src/agent_os/agent_runtime.py` | Provider fallback chain on `RuntimeProviderUnavailableError` | Single-layer fallback; no degraded-mode diagnostics |
| Autonomy Policy | `repos/packages/agent-os/src/agent_os/autonomy_policy.py` | Action approval/denial | No permission escalation path for blocked-but-necessary actions |
| Memory Pruner | `repos/packages/agent-os/src/agent_os/memory/pruner.py` | TTL + relevance decay + archive | No auto-rebuild on index corruption |
| Completion Gates | `configs/orchestrator/completion_gates.yaml` | DoD requirements by tier | Gates check correctness but not recovery completeness |

### What claw-code brings

| Claw-code Capability | Description | Integration Surface |
|---------------------|-------------|-------------------|
| Worker state machine | Spawning -> TrustRequired -> ReadyForPrompt -> PromptAccepted -> Running -> Finished/Failed | `agent_runtime.py` execution pipeline |
| Recovery recipes | Automatic recovery for 5 failure patterns | New `recovery/` module + workflow extensions |
| PermissionEnforcer | Tool gating, file write boundary checks, bash read-only heuristics | Extend `autonomy_policy.py` + `security_policy.py` |
| MCP lifecycle tracking | Server connection state, resource listing, degraded-mode reporting | Extend MCP profile consistency checker |
| Stale branch detection | Compare branch against main before test runs | Extend drift-validator or new pre-flight check |

---

## 2. Architecture: Task Execution State Machine

### 2.1 State Machine Definition

```
                    ┌──────────────┐
                    │   SPAWNING   │  ← Runtime selected, context loaded
                    └──────┬───────┘
                           │
                    ┌──────▼───────┐
                    │  PREFLIGHT   │  ← MCP health, branch freshness, config drift
                    └──────┬───────┘
                           │
              ┌────────────┼────────────┐
              │            │            │
       ┌──────▼──────┐ ┌──▼────────┐ ┌─▼────────────┐
       │ TRUST_      │ │ READY_FOR │ │  RECOVERY_   │
       │ REQUIRED    │ │ PROMPT    │ │  IN_PROGRESS │
       └──────┬──────┘ └─────┬─────┘ └──────┬───────┘
              │              │              │
              ▼              ▼              ▼
       ┌──────────────┐ ┌───▼────────┐ ┌───▼──────────┐
       │ PROMPT_      │ │  RUNNING   │ │  RECOVERY_   │
       │ ACCEPTED     │ │            │ │  SUCCEEDED   │
       └──────┬───────┘ └───┬────────┘ └──────┬───────┘
              │             │                 │
              │      ┌──────┼──────┐          │
              │      │      │      │          │
              │ ┌────▼──┐ ┌▼────┐ ┌▼────────▼┐
              │ │FAILED │ │DONE │ │RECOVERY_ │
              │ │       │ │     │ │FAILED    │
              │ └───┬───┘ └─────┘ └────┬─────┘
              │     │                  │
              │     ▼                  │
              │ ┌──────────────┐       │
              └─► RECOVERY_    ◄───────┘
                │ DISPATCHER   │
                └──────┬───────┘
                       │
                       ▼ (if all recipes exhausted)
                 ┌──────────────┐
                 │  ESCALATED   │  → eggent_escalation.py
                 └──────────────┘
```

### 2.2 Implementation: `TaskStateMachine`

**File:** `repos/packages/agent-os/src/agent_os/recovery/state_machine.py`

```python
from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime, timezone
from enum import Enum
from typing import Any


class TaskState(Enum):
    SPAWNING = "spawning"
    PREFLIGHT = "preflight"
    TRUST_REQUIRED = "trust_required"
    READY_FOR_PROMPT = "ready_for_prompt"
    PROMPT_ACCEPTED = "prompt_accepted"
    RUNNING = "running"
    FAILED = "failed"
    DONE = "done"
    RECOVERY_IN_PROGRESS = "recovery_in_progress"
    RECOVERY_SUCCEEDED = "recovery_succeeded"
    RECOVERY_FAILED = "recovery_failed"
    ESCALATED = "escalated"


# Legal transitions (state -> {allowed_next_states})
LEGAL_TRANSITIONS: dict[TaskState, set[TaskState]] = {
    TaskState.SPAWNING: {TaskState.PREFLIGHT, TaskState.FAILED},
    TaskState.PREFLIGHT: {
        TaskState.READY_FOR_PROMPT,
        TaskState.TRUST_REQUIRED,
        TaskState.RECOVERY_IN_PROGRESS,
        TaskState.FAILED,
    },
    TaskState.TRUST_REQUIRED: {TaskState.PROMPT_ACCEPTED, TaskState.FAILED},
    TaskState.READY_FOR_PROMPT: {TaskState.PROMPT_ACCEPTED, TaskState.FAILED},
    TaskState.PROMPT_ACCEPTED: {TaskState.RUNNING, TaskState.FAILED},
    TaskState.RUNNING: {
        TaskState.DONE,
        TaskState.FAILED,
        TaskState.RECOVERY_IN_PROGRESS,
        TaskState.TRUST_REQUIRED,
    },
    TaskState.FAILED: {TaskState.RECOVERY_IN_PROGRESS, TaskState.ESCALATED},
    TaskState.RECOVERY_IN_PROGRESS: {
        TaskState.RECOVERY_SUCCEEDED,
        TaskState.RECOVERY_FAILED,
        TaskState.RUNNING,  # recipe resolved inline
    },
    TaskState.RECOVERY_SUCCEEDED: {TaskState.RUNNING, TaskState.DONE},
    TaskState.RECOVERY_FAILED: {TaskState.RECOVERY_IN_PROGRESS, TaskState.ESCALATED, TaskState.FAILED},
    TaskState.ESCALATED: set(),  # terminal
    TaskState.DONE: set(),  # terminal
}


@dataclass
class StateTransition:
    from_state: TaskState
    to_state: TaskState
    reason: str
    timestamp: str = field(default_factory=lambda: datetime.now(tz=timezone.utc).isoformat())
    metadata: dict[str, Any] = field(default_factory=dict)


@dataclass
class TaskExecutionState:
    task_id: str
    current_state: TaskState = TaskState.SPAWNING
    transitions: list[StateTransition] = field(default_factory=list)
    recovery_attempts: int = 0
    max_recovery_attempts: int = 3
    active_recovery_recipe: str | None = None
    error_context: dict[str, Any] = field(default_factory=dict)

    def transition(self, to_state: TaskState, reason: str, metadata: dict[str, Any] | None = None) -> StateTransition:
        """Attempt a state transition. Raises ValueError if illegal."""
        allowed = LEGAL_TRANSITIONS.get(self.current_state, set())
        if to_state not in allowed:
            raise ValueError(
                f"Illegal transition: {self.current_state.value} -> {to_state.value}. "
                f"Allowed: {[s.value for s in allowed]}"
            )
        transition = StateTransition(
            from_state=self.current_state,
            to_state=to_state,
            reason=reason,
            metadata=metadata or {},
        )
        self.transitions.append(transition)
        self.current_state = to_state
        return transition

    def can_recover(self) -> bool:
        return self.recovery_attempts < self.max_recovery_attempts

    def record_error(self, error_type: str, error_detail: str, context: dict[str, Any] | None = None) -> None:
        self.error_context = {
            "error_type": error_type,
            "error_detail": error_detail,
            "context": context or {},
            "timestamp": datetime.now(tz=timezone.utc).isoformat(),
        }

    def to_dict(self) -> dict[str, Any]:
        return {
            "task_id": self.task_id,
            "current_state": self.current_state.value,
            "transitions": [
                {
                    "from": t.from_state.value,
                    "to": t.to_state.value,
                    "reason": t.reason,
                    "timestamp": t.timestamp,
                    "metadata": t.metadata,
                }
                for t in self.transitions
            ],
            "recovery_attempts": self.recovery_attempts,
            "max_recovery_attempts": self.max_recovery_attempts,
            "active_recovery_recipe": self.active_recovery_recipe,
            "error_context": self.error_context,
        }
```

### 2.3 Preflight Checker

**File:** `repos/packages/agent-os/src/agent_os/recovery/preflight.py`

Runs during `PREFLIGHT` state before task execution. Catches problems early:

```python
@dataclass
class PreflightResult:
    passed: bool
    checks: list[dict[str, Any]]
    degraded_capabilities: list[str]  # What works in degraded mode
    blocking_issues: list[str]

class PreflightChecker:
    """Validates environment readiness before task execution."""

    def check(self, repo_root: Path) -> PreflightResult:
        checks = [
            self._check_mcp_servers(repo_root),
            self._check_branch_freshness(repo_root),
            self._check_config_drift(repo_root),
            self._check_memory_index(repo_root),
            self._check_model_provider_availability(repo_root),
        ]
        # ... returns PreflightResult
```

**Integration point:** Called by `AgentRuntime.run()` before provider dispatch. If preflight finds issues but non-blocking ones, the task proceeds in degraded mode with capabilities noted in `enriched_route_decision`.

---

## 3. Recovery Recipes

### 3.1 Recipe Registry

**File:** `repos/packages/agent-os/src/agent_os/recovery/recipes.py`

Each recipe is a self-contained recovery module with: trigger condition, recovery steps, success criteria, and escalation fallback.

```python
from dataclasses import dataclass
from typing import Any, Protocol


@dataclass
class RecoveryResult:
    success: bool
    recipe_name: str
    actions_taken: list[str]
    recovery_time_ms: int
    metadata: dict[str, Any] = field(default_factory=dict)


class RecoveryRecipe(Protocol):
    """Interface for all recovery recipes."""

    name: str
    failure_patterns: list[str]  # Error signatures this recipe handles

    def matches(self, error_context: dict[str, Any]) -> bool:
        """Check if this recipe can handle the given error."""

    def recover(self, error_context: dict[str, Any], repo_root: Path) -> RecoveryResult:
        """Execute recovery. Return success/failure."""
```

### 3.2 Recipe: MCP Handshake Recovery

**Trigger:** `MCP server connection timeout`, `MCP handshake failed`, `MCP tool discovery error`

```python
class McpHandshakeRecovery(RecoveryRecipe):
    name = "mcp_handshake_recovery"
    failure_patterns = [
        "MCP_HANDSHAKE_FAILED",
        "MCP_CONNECTION_TIMEOUT",
        "MCP_TOOL_DISCOVERY_ERROR",
        "MCP_SERVER_UNAVAILABLE",
    ]

    def recover(self, error_context, repo_root):
        actions = []
        # Step 1: Identify failed server(s)
        failed_servers = self._parse_failed_servers(error_context)

        # Step 2: Attempt restart with exponential backoff (max 3)
        for server in failed_servers:
            for attempt in range(3):
                delay = 2 ** attempt
                result = self._restart_server(repo_root, server)
                if result.success:
                    actions.append(f"Restarted {server} on attempt {attempt + 1}")
                    break
                actions.append(f"Restart attempt {attempt + 1} for {server} failed")

        # Step 3: If still failing, activate degraded mode
        if not all_restarted:
            self._activate_degraded_mode(repo_root, failed_servers)
            actions.append("Activated degraded mode for unavailable servers")

        return RecoveryResult(
            success=True,  # Degraded mode IS success
            recipe_name=self.name,
            actions_taken=actions,
            recovery_time_ms=elapsed,
            metadata={"degraded_mode": not all_restarted, "unavailable_servers": failed_servers},
        )
```

**Degraded mode behavior:** When MCP servers are unavailable, the system logs which capabilities are missing and continues with available tools only. The route decision includes `degraded_capabilities: ["filesystem_search", "semantic_memory"]` so downstream agents know what's missing.

### 3.3 Recipe: Compile Failure Recovery

**Trigger:** Build errors, lint failures, type check errors

```python
class CompileFailureRecovery(RecoveryRecipe):
    name = "compile_failure_recovery"
    failure_patterns = [
        "NON_ZERO_EXIT",
        "BUILD_FAILED",
        "TYPE_CHECK_ERROR",
        "LINT_FAILED",
    ]

    def recover(self, error_context, repo_root):
        # Step 1: Parse error output to extract file:line:column
        errors = self._parse_compile_errors(error_context)

        # Step 2: Classify error types
        categorized = self._categorize_errors(errors)
        # { "syntax": [...], "type": [...], "import": [...], "dependency": [...] }

        # Step 3: Apply targeted fixes
        for category, errs in categorized.items():
            if category == "dependency":
                self._fix_dependency_errors(repo_root, errs)
            elif category == "import":
                self._fix_import_errors(repo_root, errs)
            # syntax/type errors require code changes -> return to RUNNING

        # Step 4: Re-run compile with narrowed scope
        return self._recompile(repo_root, scope="changed_files_only")
```

**Key difference from current error-healing.md:** Current system retries generically. This recipe *classifies* errors and applies targeted fixes before retry, reducing retry cycles from 3 to 1-2 on average.

### 3.4 Recipe: Trust Prompt Recovery

**Trigger:** Agent needs user confirmation for a gated action

```python
class TrustPromptRecovery(RecoveryRecipe):
    name = "trust_prompt_recovery"
    failure_patterns = ["TRUST_REQUIRED", "PERMISSION_DENIED", "APPROVAL_GATE_TRIGGERED"]

    def recover(self, error_context, repo_root):
        # Step 1: Check if a safer alternative exists
        action_type = error_context.get("action_type")
        alternatives = self._find_safer_alternatives(action_type)

        if alternatives:
            # Switch to lower-risk approach
            return RecoveryResult(
                success=True,
                recipe_name=self.name,
                actions_taken=[f"Switched to safer alternative: {alternatives[0]}"],
                recovery_time_ms=elapsed,
                metadata={"alternative_used": alternatives[0]},
            )

        # Step 2: Create approval ticket with context
        engine = ApprovalEngine(repo_root)
        ticket = engine.create_ticket(
            action_type=action_type,
            risk_class=error_context.get("risk_class", "unknown"),
            summary=error_context.get("summary", "Permission required"),
            run_id=error_context["run_id"],
            runtime_provider=error_context.get("runtime_provider", "unknown"),
            persona_id=error_context.get("persona_id"),
            approval_policy=error_context.get("approval_policy"),
            proposal={"original_error": error_context, "alternatives_considered": alternatives},
        )

        # Step 3: Transition to TRUST_REQUIRED state
        return RecoveryResult(
            success=False,  # Requires human input
            recipe_name=self.name,
            actions_taken=[f"Created approval ticket {ticket.id}"],
            recovery_time_ms=elapsed,
            metadata={"ticket_id": ticket.id, "requires_human": True},
        )
```

### 3.5 Recipe: Stale Branch Recovery

**Trigger:** Branch behind main by N commits or N days

```python
class StaleBranchRecovery(RecoveryRecipe):
    name = "stale_branch_recovery"
    failure_patterns = ["STALE_BRANCH", "BRANCH_BEHIND_MAIN"]

    def recover(self, error_context, repo_root):
        # Step 1: Quantify staleness
        behind_commits = self._commits_behind_main(repo_root)
        behind_days = self._days_since_branch(repo_root)

        # Step 2: If minor (<5 commits, <3 days), rebase automatically
        if behind_commits < 5 and behind_days < 3:
            self._rebase_onto_main(repo_root)
            return RecoveryResult(success=True, ...)

        # Step 3: If major, create conflict analysis and escalate
        conflicts = self._predict_merge_conflicts(repo_root)
        if conflicts:
            return RecoveryResult(
                success=False,
                actions_taken=[f"Predicted {len(conflicts)} conflicts on rebase"],
                metadata={"conflicts": conflicts, "requires_manual_merge": True},
            )
```

**Integration with drift-validator.md:** Extend drift validator to run stale branch check as part of its read-only scope, and auto-trigger this recipe when drift is detected.

### 3.6 Recipe: Prompt Misdelivery Recovery

**Trigger:** Task routed to wrong agent type or wrong complexity tier

```python
class PromptMisdeliveryRecovery(RecoveryRecipe):
    name = "prompt_misdelivery_recovery"
    failure_patterns = ["WRONG_AGENT_TYPE", "TIER_MISMATCH", "CAPABILITY_NOT_AVAILABLE"]

    def recover(self, error_context, repo_root):
        # Step 1: Re-run triage with current context
        new_route = self._retriage(error_context, repo_root)

        # Step 2: If different route found, re-dispatch
        if new_route != error_context.get("original_route"):
            self._re_dispatch(new_route, error_context)
            return RecoveryResult(
                success=True,
                actions_taken=[f"Re-routed from {error_context['original_route']} to {new_route}"],
                metadata={"original_route": error_context["original_route"], "new_route": new_route},
            )

        # Step 3: If no better route, escalate
        return RecoveryResult(success=False, metadata={"no_better_route": True})
```

### 3.7 Recipe Index

| Recipe | File | Trigger Patterns | Auto-Recover | Escalates When |
|--------|------|-----------------|--------------|----------------|
| MCP Handshake | `recipes/mcp_handshake.py` | `MCP_*` errors | Yes (degraded mode) | All servers down |
| Compile Failure | `recipes/compile_failure.py` | `NON_ZERO_EXIT`, `BUILD_FAILED` | Yes (targeted fix) | Fix requires arch change |
| Trust Prompt | `recipes/trust_prompt.py` | `TRUST_REQUIRED`, `PERMISSION_DENIED` | Creates ticket | Timeout on ticket |
| Stale Branch | `recipes/stale_branch.py` | `STALE_BRANCH` | Yes (if minor) | Conflicts predicted |
| Prompt Misdelivery | `recipes/misdelivery.py` | `WRONG_AGENT_TYPE`, `TIER_MISMATCH` | Re-routes | No better route |

---

## 4. Recovery Dispatcher

**File:** `repos/packages/agent-os/src/agent_os/recovery/dispatcher.py`

The dispatcher matches error context to the best recipe and orchestrates recovery:

```python
class RecoveryDispatcher:
    def __init__(self, repo_root: Path):
        self.repo_root = repo_root
        self.recipes: list[RecoveryRecipe] = [
            McpHandshakeRecovery(),
            CompileFailureRecovery(),
            TrustPromptRecovery(),
            StaleBranchRecovery(),
            PromptMisdeliveryRecovery(),
        ]

    def dispatch(self, error_context: dict, execution_state: TaskExecutionState) -> RecoveryResult:
        # 1. Find matching recipe(s)
        candidates = [r for r in self.recipes if r.matches(error_context)]
        if not candidates:
            return RecoveryResult(success=False, recipe_name="none", actions_taken=[])

        # 2. Try recipes in priority order
        for recipe in candidates:
            execution_state.active_recovery_recipe = recipe.name
            execution_state.transition(TaskState.RECOVERY_IN_PROGRESS, f"Dispatching {recipe.name}")
            result = recipe.recover(error_context, self.repo_root)

            if result.success:
                execution_state.transition(TaskState.RECOVERY_SUCCEEDED, f"{recipe.name} succeeded")
                return result

            execution_state.recovery_attempts += 1
            execution_state.transition(TaskState.RECOVERY_FAILED, f"{recipe.name} failed (attempt {execution_state.recovery_attempts})")

            if not execution_state.can_recover():
                break

        # 3. All recipes exhausted -> escalate via eggent_escalation
        return self._escalate(error_context, execution_state)
```

**Integration with existing escalation:** When `can_recover()` returns False, the dispatcher calls `EggentEscalationEngine.decide()` with the accumulated error context. This replaces the current "max 3 retries -> escalate" in error-healing.md with a more intelligent "try all matching recipes, each with their own retry logic, then escalate with full context."

---

## 5. Integration Points

### 5.1 AgentRuntime Enhancement

Modify `AgentRuntime.run()` to use the state machine:

```python
def run(self, agent_input: AgentInput) -> AgentOutput:
    exec_state = TaskExecutionState(task_id=agent_input.run_id)

    try:
        # SPAWNING -> PREFLIGHT
        exec_state.transition(TaskState.PREFLIGHT, "Runtime selected, starting preflight")

        # Run preflight checks
        preflight = self.preflight.check(self.repo_root)
        if preflight.blocking_issues:
            exec_state.record_error("PREFLIGHT_FAILED", "; ".join(preflight.blocking_issues))
            exec_state.transition(TaskState.FAILED, "Preflight checks failed")
            return self._handle_failure(exec_state, agent_input)

        # Inject degraded capabilities into route decision
        if preflight.degraded_capabilities:
            agent_input.route_decision["degraded_capabilities"] = preflight.degraded_capabilities

        # PREFLIGHT -> READY_FOR_PROMPT (or TRUST_REQUIRED)
        exec_state.transition(TaskState.READY_FOR_PROMPT, "Preflight passed")

        # ... existing provider resolution ...
        provider = self.runtime_registry.get_provider(runtime_provider_name)

        # READY_FOR_PROMPT -> PROMPT_ACCEPTED -> RUNNING
        exec_state.transition(TaskState.PROMPT_ACCEPTED, "Provider acquired")
        exec_state.transition(TaskState.RUNNING, "Executing via " + runtime_provider_name)

        result = provider.run(normalized_input, ...)

        # RUNNING -> DONE
        exec_state.transition(TaskState.DONE, "Execution completed")
        return result

    except (RuntimeProviderUnavailableError, RuntimeProviderExecutionError) as exc:
        exec_state.record_error(type(exc).__name__, str(exc))
        exec_state.transition(TaskState.FAILED, f"Provider error: {exc}")
        return self._handle_failure(exec_state, agent_input)

def _handle_failure(self, exec_state: TaskExecutionState, agent_input: AgentInput) -> AgentOutput:
    # Attempt recovery
    dispatcher = RecoveryDispatcher(self.repo_root)
    result = dispatcher.dispatch(exec_state.error_context, exec_state)

    if result.success:
        # Retry execution after recovery
        return self.run(agent_input)  # Re-entrant

    # Escalate via eggent_escalation
    escalation = self.escalation_engine.decide(...)
    return AgentOutput(status="escalated", ...)
```

### 5.2 Error Healing Workflow Update

Update `.agent/workflows/error-healing.md` Section 4 (Verification Loop):

**Current:**
```
Loop: If Fail -> Retry Step 2 with new error info (Max Retries: 3)
```

**Proposed:**
```
Loop: If Fail -> Recovery Dispatcher matches error to recipe(s)
  1. Recipe executes targeted recovery
  2. Re-run verification
  3. If recipe succeeded -> continue
  4. If recipe failed -> try next matching recipe
  5. If all recipes exhausted -> Escalate (Section 4.1)

Max recipe attempts: per-recipe configurable (default: 2)
Max total recovery cycles: 3 (preserves current escalation threshold)
```

### 5.3 Drift Validator Enhancement

Extend `.agent/workflows/drift-validator.md` to include recovery triggers:

```markdown
## New Scope (auto-trigger recovery)
- Stale branch detection → auto-trigger `stale_branch_recovery` recipe
- MCP profile drift → auto-trigger `mcp_handshake_recovery` recipe
- Config inconsistency → generate `diff-spec` proposal → auto-apply if low-risk

## Guardrails (unchanged)
- Never modify files without approval ticket (except: auto-rebase <5 commits)
- Never print secret values
```

### 5.4 Observability Enhancements

Add new event types to `observability.py`:

```python
# New event types for recovery system
RECOVERY_EVENTS = [
    "recovery_dispatched",      # Dispatcher selected a recipe
    "recovery_succeeded",       # Recipe completed successfully
    "recovery_failed",          # Recipe could not recover
    "recovery_escalated",       # All recipes exhausted, escalated
    "preflight_passed",         # All preflight checks passed
    "preflight_degraded",       # Passed but with degraded capabilities
    "preflight_blocked",        # Blocking issues found
    "state_transition",         # State machine transition
]
```

Each recovery event includes: `recipe_name`, `attempt_number`, `recovery_time_ms`, `degraded_mode` (bool).

---

## 6. Degraded Mode Operation

### 6.1 Capability Matrix

When MCP servers or model providers are unavailable, the system operates in degraded mode with a reduced capability set:

| Degraded Scenario | Available | Unavailable | Fallback Behavior |
|------------------|-----------|-------------|-------------------|
| MCP filesystem down | All non-fs tools | File read/write via MCP | Direct file access (with path validation per ADR-005) |
| MCP search down | Filesystem, memory | Semantic search | BM25-only retrieval (lexical) |
| Memory index corrupt | All tools | Semantic retrieval | Auto-rebuild index, use BM25 during rebuild |
| Primary model down | Fallback models | Primary model | Route to next model in fallback chain |
| All models down | Local tools | LLM reasoning | Execute deterministic workflows only (no AI) |

### 6.2 Degraded Mode Protocol

```python
@dataclass
class DegradedModeState:
    active: bool
    unavailable_services: list[str]
    degraded_capabilities: list[str]
    fallback_strategies: dict[str, str]  # capability -> strategy
    estimated_recovery_time: str | None  # ETA if known

class DegradedModeManager:
    """Tracks and manages degraded mode state."""

    def activate(self, service: str, capability_impact: list[str]) -> DegradedModeState:
        # Add to unavailable, compute degraded capabilities
        # Emit "degraded_mode_activated" event
        # Update route decision with degraded_capabilities
        ...

    def deactivate(self, service: str) -> DegradedModeState:
        # Remove from unavailable, recompute
        # Emit "degraded_mode_deactivated" event
        ...

    def is_operational(self, required_capabilities: list[str]) -> tuple[bool, list[str]]:
        """Check if required capabilities are available."""
        missing = [c for c in required_capabilities if c in self.degraded_capabilities]
        return (len(missing) == 0, missing)
```

---

## 7. Self-Healing Workflows

### 7.1 Architecture

Self-healing workflows are triggered automatically by the recovery dispatcher when specific patterns are detected. They extend the existing workflow system:

```
.agent/workflows/
├── error-healing.md          # Updated with recovery integration
├── drift-validator.md        # Updated with auto-repair triggers
├── recovery/
│   ├── mcp-handshake.md      # MCP server auto-restart workflow
│   ├── compile-fix.md        # Intelligent compile error recovery
│   ├── stale-branch.md       # Branch freshness enforcement
│   └── permission-escalation.md  # Trust prompt escalation path
```

### 7.2 Auto-Escalation Path

The escalation path is now multi-dimensional:

```
Error detected
  → Recovery Dispatcher (try all matching recipes)
    → Recipe-specific recovery (with its own retry logic)
      → If all recipes fail → EggentEscalationEngine
        → Worker (if attempts < max)
          → Specialist (if attempts < max)
            → Supervisor (final)
              → Human audit (C4/C5 only)
                → Council review (C5 only)
```

This replaces the current flat "3 retries -> escalate" with a **recovery ladder** where each rung is a different recipe, and the eggent escalation engine is the top of the ladder.

---

## 8. Implementation Plan

### Phase 1: Foundation (Week 1-2)

| Task | File | Effort |
|------|------|--------|
| Implement `TaskStateMachine` | `repos/packages/agent-os/src/agent_os/recovery/state_machine.py` | 2 days |
| Implement `PreflightChecker` | `repos/packages/agent-os/src/agent_os/recovery/preflight.py` | 2 days |
| Define `RecoveryRecipe` interface | `repos/packages/agent-os/src/agent_os/recovery/recipes.py` | 1 day |
| Implement `RecoveryDispatcher` | `repos/packages/agent-os/src/agent_os/recovery/dispatcher.py` | 2 days |
| Unit tests for state machine | `repos/packages/agent-os/tests/test_recovery_state_machine.py` | 1 day |

### Phase 2: Recipes (Week 3-4)

| Task | File | Effort |
|------|------|--------|
| MCP Handshake Recovery | `repos/packages/agent-os/src/agent_os/recovery/recipes/mcp_handshake.py` | 2 days |
| Compile Failure Recovery | `repos/packages/agent-os/src/agent_os/recovery/recipes/compile_failure.py` | 2 days |
| Trust Prompt Recovery | `repos/packages/agent-os/src/agent_os/recovery/recipes/trust_prompt.py` | 1 day |
| Stale Branch Recovery | `repos/packages/agent-os/src/agent_os/recovery/recipes/stale_branch.py` | 1 day |
| Prompt Misdelivery Recovery | `repos/packages/agent-os/src/agent_os/recovery/recipes/misdelivery.py` | 1 day |

### Phase 3: Integration (Week 5)

| Task | File | Effort |
|------|------|--------|
| Update `AgentRuntime.run()` | `repos/packages/agent-os/src/agent_os/agent_runtime.py` | 2 days |
| Update error-healing.md | `.agent/workflows/error-healing.md` | 0.5 days |
| Update drift-validator.md | `.agent/workflows/drift-validator.md` | 0.5 days |
| Add observability events | `repos/packages/agent-os/src/agent_os/observability.py` | 1 day |
| Implement DegradedModeManager | `repos/packages/agent-os/src/agent_os/recovery/degraded_mode.py` | 1.5 days |

### Phase 4: Testing & Validation (Week 6)

| Task | Effort |
|------|--------|
| Integration tests for all recipes | 2 days |
| Chaos testing (kill MCP servers mid-task) | 1 day |
| Performance benchmark (recovery overhead) | 0.5 days |
| Update completion gates if needed | 0.5 days |

---

## 9. Unique Value Proposition

### What makes this integration "genius"

1. **Composable recovery, not monolithic retry.** Current system retries blindly. Proposed system matches errors to targeted recipes, each with domain-specific recovery logic. This is the difference between "try again" and "here's exactly what went wrong and how to fix it."

2. **Degraded mode is a feature, not a bug.** When MCP servers go down, the system doesn't fail -- it continues with reduced capabilities and logs exactly what's missing. This is inspired by claw-code's degraded-mode reporting but integrated into the route decision so downstream agents know what capabilities are available.

3. **State machine observability.** Every state transition is recorded with timestamp, reason, and metadata. This means you can replay the entire execution history of any task and understand exactly what happened, when, and why. This is invaluable for debugging and for the C5 council review process.

4. **Recovery ladder before escalation.** Instead of "3 retries -> escalate to specialist," the system climbs a recovery ladder: try recipe A -> try recipe B -> try recipe C -> escalate. Each recipe is a different recovery strategy, so the system tries 3-5 different approaches before escalating, vs. 3 identical retries.

5. **Preflight catches problems before they happen.** The preflight checker runs before task execution, catching stale branches, MCP health issues, config drift, and memory index corruption. This shifts error detection left -- problems are caught before expensive execution begins.

6. **Zero breaking changes.** The state machine wraps around existing `AgentRuntime.run()` without changing its interface. Recovery recipes call existing `EggentEscalationEngine` when exhausted. Degraded mode injects additional fields into `route_decision` which is already a dict. Existing workflows continue to work.

---

## 10. Configuration

Add to `configs/orchestrator/router.yaml`:

```yaml
recovery:
  enabled: true
  max_recovery_cycles: 3
  max_recovery_attempts_per_recipe: 2
  preflight:
    enabled: true
    checks:
      - mcp_health
      - branch_freshness
      - config_drift
      - memory_index
  degraded_mode:
    allow_execution: true          # Continue with reduced capabilities
    require_notification: true     # Emit event when degraded mode activates
    blocked_capabilities: []       # Capabilities that CANNOT be degraded
  recipes:
    mcp_handshake:
      enabled: true
      max_server_restarts: 3
      restart_backoff_ms: [2000, 4000, 8000]
    compile_failure:
      enabled: true
      error_classification: true
      auto_fix_categories: [dependency, import]
    trust_prompt:
      enabled: true
      create_ticket: true
      timeout_seconds: 300
    stale_branch:
      enabled: true
      auto_rebase_threshold_commits: 5
      auto_rebase_threshold_days: 3
    prompt_misdelivery:
      enabled: true
      retriage_on_mismatch: true
```

---

## 11. Metrics & Observability Dashboard

Track these metrics to measure recovery effectiveness:

| Metric | Description | Target |
|--------|-------------|--------|
| `recovery_success_rate` | % of recovery attempts that succeed | > 70% |
| `mean_recovery_time_ms` | Average time to recover from failure | < 5000ms |
| `recovery_escalation_rate` | % of recoveries that still escalate | < 15% |
| `preflight_failure_rate` | % of tasks blocked at preflight | < 5% |
| `degraded_mode_frequency` | How often degraded mode activates | < 2% of tasks |
| `recipe_hit_rate` | Most-used recovery recipes | Track distribution |
| `mean_time_to_escalation` | Time from error to escalation | < 15000ms |

---

## 12. Risk Assessment

| Risk | Impact | Mitigation |
|------|--------|------------|
| Recovery recipe introduces new bugs | High | Each recipe has unit tests + integration tests in Phase 4 |
| State machine adds latency | Low-Medium | State transitions are in-memory; preflight adds ~200ms |
| Degraded mode produces incorrect results | Medium | Blocked capabilities list prevents unsafe degradation |
| Recipe matches wrong error pattern | Medium | Recipes have narrow failure_patterns; conservative matching |
| Recovery loop becomes infinite | High | `max_recovery_cycles` and `can_recover()` guard against loops |

---

## 13. Files to Create/Modify

### New files:
- `repos/packages/agent-os/src/agent_os/recovery/__init__.py`
- `repos/packages/agent-os/src/agent_os/recovery/state_machine.py`
- `repos/packages/agent-os/src/agent_os/recovery/preflight.py`
- `repos/packages/agent-os/src/agent_os/recovery/dispatcher.py`
- `repos/packages/agent-os/src/agent_os/recovery/degraded_mode.py`
- `repos/packages/agent-os/src/agent_os/recovery/recipes/__init__.py`
- `repos/packages/agent-os/src/agent_os/recovery/recipes/mcp_handshake.py`
- `repos/packages/agent-os/src/agent_os/recovery/recipes/compile_failure.py`
- `repos/packages/agent-os/src/agent_os/recovery/recipes/trust_prompt.py`
- `repos/packages/agent-os/src/agent_os/recovery/recipes/stale_branch.py`
- `repos/packages/agent-os/src/agent_os/recovery/recipes/misdelivery.py`
- `repos/packages/agent-os/tests/test_recovery_state_machine.py`
- `repos/packages/agent-os/tests/test_recovery_preflight.py`
- `repos/packages/agent-os/tests/test_recovery_dispatcher.py`
- `repos/packages/agent-os/tests/test_recovery_recipes.py`
- `.agent/workflows/recovery/mcp-handshake.md`
- `.agent/workflows/recovery/compile-fix.md`
- `.agent/workflows/recovery/stale-branch.md`
- `.agent/workflows/recovery/permission-escalation.md`

### Modified files:
- `repos/packages/agent-os/src/agent_os/agent_runtime.py` (integrate state machine + preflight)
- `repos/packages/agent-os/src/agent_os/observability.py` (add recovery event types)
- `.agent/workflows/error-healing.md` (update retry loop with recovery dispatcher)
- `.agent/workflows/drift-validator.md` (add recovery triggers)
- `configs/orchestrator/router.yaml` (add recovery config section)
- `configs/orchestrator/completion_gates.yaml` (add recovery gate check for C4+)

---

## 14. Backwards Compatibility

- **Existing workflows continue to work.** The state machine wraps around `AgentRuntime.run()` without changing its signature.
- **EggentEscalationEngine is enhanced, not replaced.** It remains the final escalation target when recovery is exhausted.
- **Error codes are preserved.** All existing exception types (`RuntimeProviderUnavailableError`, `ToolExecutionError`, etc.) are still raised.
- **Observability is additive.** New event types are added; existing events are unchanged.
- **Feature flag for gradual rollout.** `recovery.enabled` in router.yaml allows toggling the entire system on/off.
