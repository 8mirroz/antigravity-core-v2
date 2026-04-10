# Agent OS MVP Integration Guide (2026-02-16)

## Scope
This implementation delivers the minimal multi-model integration stack:
- Core orchestrator: `agent-os`
- Default local JSONL memory + optional `memU Cloud` search backend via `MemoryStore` feature flag
- Hybrid model routing: `gateway + direct` with budget guards
- Tooling contracts: `Tool`, `Retriever`, `MemoryStore`, `CodeEditor`, `Agent`
- Minimal app layer: `sandbox/template-nextjs` with MUI

## Integration seams
1. `Core Orchestrator <-> Model Router`
2. `Core Orchestrator <-> Tooling/Knowledge/Memory`
3. `App Layer <-> Core Orchestrator`

## Bootstrap
```bash
bash repos/packages/agent-os/scripts/bootstrap_env.sh
```

## Validate
```bash
bash repos/packages/agent-os/scripts/run_smoke_checks.sh
bash repos/packages/agent-os/scripts/run_integration_tests.sh
python3 repos/packages/agent-os/scripts/run_regression_suite.py
```

## Router usage
```bash
python3 repos/packages/agent-os/scripts/swarmctl.py route "fix auth regression" --task-type T2 --complexity C4
python3 repos/packages/agent-os/scripts/swarmctl.py route "investigate architecture" --mode legacy
```

## Optional adapters policy
- `autogen`: disabled by default, gate `ENABLE_AUTOGEN_ADAPTER=true`
- `gpt-engineer`: disabled by default, gate `ENABLE_GPTE_ADAPTER=true`
- `letta`: disabled by default, gate `ENABLE_LETTA_ADAPTER=true`

Source of truth: `configs/tooling/optional_adapters.json`

## Contracts
Machine-readable contract spec: `configs/tooling/integration_contracts.json`

## Metrics targets
- pass rate >= 95%
- tool success rate >= 92%
- flake rate <= 3%
- patch acceptance rate >= 70% (phase 2), >= 80% (phase 3)

## Notes
- `ROUTER_MODE=legacy` preserves existing `.agent/config/model_router.yaml` behavior.
- `AGENT_OS_TRACE_FILE` enables JSONL event traces.
- Phase 1 `memU` integration does not change MCP profiles/local `mcp_config`; it extends `agent-os` `MemoryStore` only.
