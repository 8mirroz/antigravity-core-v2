# ADR-007: Parent/Child Subagent Runtime Parity

## Status

Accepted, feature-gated rollout.

## Context

Agent-OS had routing, role contracts, workflow metadata, and handoff policies, but no runtime object for child execution. Hermes' subprocess manager was a separate, non-governed path. As a result, delegation could not enforce capability boundaries, workspace isolation, resumption, or parent-owned observability.

## Decision

`agent-os` is the canonical parent/child runtime for C4-C5 Swarm workflows.

- A `ChildTaskSpec` carries parent run ID, stage, role, mode, context, inherited tool/MCP policy, depth, and resume token.
- `explore` and `review` are read-only. `worker` must receive an isolated git worktree. Parent workspace writes are not granted to children.
- Child policy is the intersection of parent access and mode access. A child may narrow access but cannot add a tool or MCP profile.
- Delegation depth is fixed at one for v1. Nested child requests are blocked and traced.
- Child state and summaries persist in `.agent/runtime/child-tasks.json`; a completed task with the same child ID resumes its recorded session instead of running again.
- Parent owns scheduling, workspace leases, and final apply/merge decisions. Worker worktrees remain pending review; automatic merge is prohibited.
- Activation requires `ENABLE_SWARM_PARENT_CHILD_V1=true` and applies only to C4/C5 requests with a resolved registry workflow.

## Consequences

The runtime now provides durable parent/child linkage, safe worktree isolation, traceable lifecycle events, and summary-oriented handoffs. Existing non-Swarm dispatch remains backward-compatible while the flag is disabled.

This does not make an acknowledgement-only provider into an execution engine. `agent_os_python` may complete context acceptance while verification remains `not-run`; any write-capable provider must consume the inherited policy and workspace fields before broad rollout.

## Alternatives Rejected

- Skill-only handoffs: cannot enforce execution policy or persistence.
- Hermes subprocess manager as the canonical runtime: lacks Agent-OS governance and trace parity.
- Automatic merge from a worker worktree: violates parent-controlled integration and makes concurrent fan-out unsafe.
