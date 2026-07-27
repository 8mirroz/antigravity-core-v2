# Parent/Child Runtime: Verification and Review

Date: 2026-07-27
Scope: Agent-OS C4-C5 Swarm Path, commit `451b628`

## Verdict

The parent/child scheduler boundary is working as designed in a local live C4 run: four workflow stages were scheduled, capability policies were narrowed, two worker stages received isolated git worktrees, child state persisted, and a second invocation resumed every child without redispatching the provider.

It is not ready for global production enablement. The current default provider only acknowledges work, and the CLI returns exit code zero even though the C4-required handoff contract is missing. The latter is a release-blocking correctness gap for any automated rollout.

## Commands and Results

| Command | Result | Evidence |
| --- | --- | --- |
| `uv run pytest -q tests/test_child_runtime.py tests/test_agent_runtime_dispatch.py tests/test_runtime_registry.py tests/test_security_policy_runtime.py tests/test_trace_validator.py tests/test_trace_schema_mirror.py` | PASS | `24 passed in 0.29s` |
| `uv run pytest -q tests` | PARTIAL | `508 passed, 13 skipped, 3 failed` |
| `uv run python -m compileall -q src/agent_os` | PASS | Exit `0` |
| `python3 -m unittest -q test_subagent_manager.py` | PASS | `Ran 2 tests ... OK` |
| `ENABLE_SWARM_PARENT_CHILD_V1=true ... swarmctl.py run ... --complexity C4` | PASS WITH GAP | Four child tasks completed; `test_report.status=not-run`; handoff validation `missing` |
| Fixed-parent-ID runtime replay | PASS | Four children returned `resumed=true` with unchanged resume tokens |
| `make repo-doctor` | BLOCKED | 32 pre-existing hygiene violations |
| `make doctor` | BLOCKED | NotebookLM integration pin/auth-source check failed; swarmctl and wiki subchecks passed |
| `make verify-core` / `make verify-release` | UNAVAILABLE | Targets are absent in this worktree Makefile |
| `python3 scripts/validation/validate_release_readiness.py` | PASS | GREEN across five release validators and deprecated-reference check |

## Live Evidence

Live run ID: `625a3bf3-f181-41cd-a99c-b858972ae602`.

- Workflow stages: `plan`, `sprint`, `integrate`, `audit`.
- `plan` and `audit` used read-only policy and received no workspace lease.
- `sprint` and `integrate` received distinct worktrees under `.agent/runtime/worktrees/`.
- `.agent/runtime/child-tasks.json` contains four persisted records, each with parent linkage and a stable resume token.
- Trace contained four `child_task_started` and four `child_task_completed` events. The replay returned all four children with `resumed=true` and did not emit fresh start events.
- The acknowledgement-only `agent_os_python` provider correctly left verification as `not-run`; it did not claim a pass.

## Review Findings

### P1: Required handoff contract does not gate a successful run

The live C4 route declares `handoff.required=true`, yet `handoff_contract_validation.status` was `missing` for every child. `swarmctl run` still returned status `completed` and exit code `0`. Automation can therefore report a successful C4/C5 run without the mandatory inter-stage contract. Make this validation a non-zero exit and/or convert the parent output to `blocked` before enabling the flag outside a controlled rollout.

### P1: No execution-capable provider is integrated with the child contract

`agent_os_python` accepts child context but does not consume `workspace_path`, `tool_allowlist`, or `mcp_profiles` to modify code or run tests. This is honest in telemetry (`not-run`) but means the system currently orchestrates acknowledgements, not agent work. Register and audit a concrete provider before calling the feature production-ready.

### P2: Worktree lifecycle is incomplete

Worker worktrees persist for explicit parent review, but the runtime has no lease expiry, cleanup command, apply/merge workflow, or stale-worktree detector. Repeated real workloads will accumulate worktrees and can leave ambiguous ownership.

### P2: Resume is durable but under-observed

Resume works correctly, but it emits no `child_task_resumed` event. Operators can infer it only from the result payload and state file; add a dedicated lifecycle event and metrics dimension.

## Strengths

- Feature flag confines the behavior to explicit C4/C5 rollout; legacy dispatch remains unchanged when disabled.
- Child policies are intersections of parent authority and mode policy, so a child cannot add tools or MCP profiles.
- Depth is bounded to one, protecting against recursive delegation.
- Worker children receive actual isolated git worktrees, not logical path labels.
- Child state, parent linkage, summaries, and resume tokens are persisted without storing provider transcripts.
- Lifecycle events make normal start/completion/failure/blocking observable and schemas validate them.

## Ratings

| Dimension | Rating | Rationale |
| --- | ---: | --- |
| Orchestration correctness | 8/10 | Live stage scheduling, policy, isolation, persistence, and resume are proven. Required handoff gating lowers the score. |
| Isolation and security | 8/10 | Capability narrowing, bounded depth, and real worktrees are strong; lease lifecycle remains open. |
| Observability and recovery | 7/10 | Core lifecycle traces and durable resume work; resume-specific eventing and stale lease operations are missing. |
| Real work execution | 2/10 | Default provider is acknowledgement-only and runs no tools or verification. |
| Repository and release readiness | 5/10 | Direct release validator is GREEN, but repo hygiene, NotebookLM pinning, and missing Make targets make the operational release surface inconsistent. |
| Overall today | 6/10 | A solid scheduler foundation and safe controlled-rollout candidate, not a globally enabled autonomous runtime. |

## Next Required Work

1. Fail C4/C5 runs when a required handoff contract is absent, then add an integration test asserting non-zero CLI exit.
2. Integrate one real, audited provider that enforces inherited child policy and executes only inside the supplied worktree.
3. Add worktree lease cleanup/apply semantics and a stale-lease doctor check.
4. Emit `child_task_resumed` and materialize resume latency/count in the scorecard.
5. Restore canonical `verify-core` and `verify-release` Make targets, and reconcile the 32 hygiene violations and NotebookLM version pin independently of this runtime.
