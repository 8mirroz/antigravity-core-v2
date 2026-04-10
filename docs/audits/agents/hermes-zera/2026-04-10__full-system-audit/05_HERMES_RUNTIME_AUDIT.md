# 05. Hermes Runtime Audit

## Where Real Planning Happens
- Command classification and degrade paths: `ZeraCommandOS.resolve_command()`.
- Provider choice: `RuntimeRegistry.resolve()`.
- Workflow context selection: `RegistryWorkflowResolver`, not `WorkflowRouter`.
- L1 prompt shaping: `ProfileManager.get_summary_context()` injected in `AgentRuntime.run()`.

## Where Silent Degradation Starts
- `RuntimeRegistry.resolve()` can choose a provider that later fails during `get_provider()` or execution.
- `agent_runtime.py` emits `runtime_provider_selected` before provider instantiation.
- On fallback to `agent_os_python`, run still ends with `agent_run_completed` and `verification_result.status=ok` though verification never ran.

## Decision Map
- `zera:*` request -> resolve command -> enrich route -> resolve provider/profile -> emit runtime selection -> run provider -> optionally enqueue background jobs.
- For `T7`, config tries to prefer `zeroclaw`; if unavailable or blocked, system falls back.
- Source-tier policy can block capability promotion and constrain provider/profile.

## Fallback Map
- Command fallback: `zera:research -> zera:critic`, `zera:architect -> zera:plan`, etc.
- Runtime fallback: declared in `runtime_providers.json`; observed 37 `runtime_provider_fallback` events in trace.
- Recovery instrumentation exists, but benchmark failure taxonomy still collapses many failures to `unknown`.

## Autonomy Boundary Map
- Declarative autonomy: `autonomy_policy.yaml`, `background_jobs.yaml`, `zeroclaw_profiles.json`.
- Reachable autonomy: primarily `zeroclaw` path only.
- Default `agent_os_python` path offers almost no real autonomy, tool execution, or verification.

## Invisible Failure Report
- Provider success is overstated because selection is logged earlier than provider readiness.
- Verification layer is overstated because `not-run` is wrapped as `status=ok`.
- Hermes adapter docs overstate available workspace/tool fidelity relative to current reachable path.

## Verdict
- Hermes runtime is **workable as a dispatcher and contract carrier**, but **not production-grade as a reliable execution engine** in its default path.
