# ADR-006: Claw-Code Integration Roadmap

## Status

Accepted for phased, opt-in implementation.

## Context

`explore/claw-code-council-decision.md` is a strategy memo, not an implementation contract. Its projected improvements, including higher skill compliance and fewer swarm conflicts, are target hypotheses until backed by repo benchmarks.

The current Agent OS integration seams are config-backed runtime providers, `RuntimeProvider.run()`, `RuntimeRegistry`, `swarmctl`, and the `ACTIVE_SKILLS.md` publishing pipeline. The upstream claw-code roadmap emphasizes machine-readable state, typed recovery, branch awareness, plugin/MCP lifecycle reporting, and lane events.

## Decision

Implement claw-code integration in phases and keep every new surface disabled by default:

1. Add a `claw_code` runtime provider behind `ENABLE_CLAW_CODE`.
2. Add typed recovery primitives for provider startup, stdio JSON, MCP handshake, stale branch, compile, test, and plugin startup failures.
3. Add a 12-state recovery lifecycle trace (`SUBMITTED`, `SPAWNING`, `PREFLIGHT`, `RUNNING`, `BLOCKED`, `RECOVERY_IN_PROGRESS`, `DEGRADED`, `ESCALATED`, `VERIFYING`, `DONE`, `FAILED`, `CANCELLED`) before wiring it to autonomous mutation.
4. Extend skill publishing to preserve legacy `SKILL.md` behavior while validating optional `plugin.json` hook metadata against `agent_os.plugin_contracts` and `configs/tooling/plugin_schema.json`.
5. Add an optional `lsp-code` MCP profile gated by `ENABLE_LSP_BRIDGE`; do not route to it by default.
6. Add Event-Driven Swarm v2 lane-event and branch-lock contracts gated by `ENABLE_SWARM_V2`.

## Consequences

- `agent_os_python` remains the default runtime.
- `claw_code` falls back through `zeroclaw` and then `agent_os_python` (when enabled/available).
- Recovery events are observational first; autonomous mutation remains deferred.
- Unsupported skill plugin hooks fail during publication instead of failing at runtime.
- LSP and swarm contracts are present for later integration but are not default execution paths.

## Validation

- Runtime registry and dispatch tests cover disabled fallback, env enablement, health probe, stdio JSON execution, and stdio JSON failure recovery events.
- Recovery tests cover the initial failure taxonomy and structured event payloads.
- Skill publishing tests cover legacy skills, supported plugin metadata, and unsupported hook rejection.
- Swarm tests cover lane-event JSONL round trip and branch-lock collision detection.
