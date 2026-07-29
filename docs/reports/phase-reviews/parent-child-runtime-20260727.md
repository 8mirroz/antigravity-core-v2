# Parent/Child Runtime Review

Date: 2026-07-27
Scope: Agent-OS C4-C5 Swarm Path

## Delivered

- `ChildRuntime` is the parent-owned execution boundary for workflow stages.
- Each child has a durable task record under `.agent/runtime/child-tasks.json`, a stable resume token, a bounded summary, and parent linkage.
- Modes are enforced as policy intersections: `explore` and `review` are read-only; `worker` receives an isolated git worktree lease. A child cannot exceed `max_depth=1`.
- Child MCP profiles and tools can only be narrowed from parent policy. The scheduler never grants a new connector surface.
- C4/C5 activation is explicit through `ENABLE_SWARM_PARENT_CHILD_V1`; legacy dispatch remains unchanged while the flag is absent.
- Trace Event v2 now contains `child_task_started`, `child_task_completed`, `child_task_failed`, and `child_task_blocked`.
- Hermes receives the same validated child envelope and summary shape through a compatibility adapter; it remains outside the runtime registry until a provider-level security audit is complete.

## Evidence

- Focused contract, dispatch, registry, security, and trace tests pass.
- The worker integration test initializes a real git repository and proves that the provider receives a linked worktree rather than the parent repository path.
- The C4 integration test proves that the feature flag routes a registry workflow through the child scheduler and returns child summaries in `AgentOutput.meta`.

## Review Findings

No blocking defect was found in the added runtime boundary.

The current built-in `agent_os_python` provider is intentionally an acknowledgement-only backend: it accepts a child context but does not mutate code or run verification. The parent runtime therefore reports `test_report.status: not-run` in this case rather than incorrectly claiming a pass. A provider that performs tools or writes must consume the inherited `tool_allowlist`, `mcp_profiles`, and `workspace_path`; this is the remaining production-provider integration gate before enabling the flag globally.

## Operational Use

Enable only for a controlled C4/C5 rollout:

```bash
ENABLE_SWARM_PARENT_CHILD_V1=true make verify-core
```

Worker worktrees are retained under `.agent/runtime/worktrees/` for parent review and explicit apply/merge. They are not merged automatically.
