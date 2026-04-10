# 02. Runtime Graph

## Реальный путь исполнения
1. User/CLI вызывает `scripts/zera-command.sh`.
2. Shell bridge делает `uv run python ../../../scripts/zera_command_runtime.py`.
3. `scripts/zera_command_runtime.py` использует `agent_os.zera_command_os.ZeraCommandOS`.
4. `ZeraCommandOS` читает `configs/tooling/zera_command_registry.yaml`, `zera_client_profiles.yaml`, `zera_branching_policy.yaml`, `zera_research_registry.yaml`, `zera_skill_foundry.yaml`, `zera_external_imports.yaml`, `zera_growth_governance.json`, `zera_mode_router.json`.
5. Для runtime dispatch `agent_os.agent_runtime.AgentRuntime`:
   - инжектит `configs/orchestrator/user_profile.json` в `objective`;
   - при `zera:*` повторно прогоняет `ZeraCommandOS.resolve_command`;
   - выбирает provider через `agent_os.runtime_registry.RuntimeRegistry`.
6. `RuntimeRegistry` читает `configs/tooling/runtime_providers.json`, `configs/tooling/zeroclaw_profiles.json`, `configs/tooling/source_trust_policy.yaml`.
7. Дальше один из reachable providers:
   - `agent_os_python`: пишет telemetry и завершает run без реального исполнения/verification;
   - `zeroclaw`: может эмитить autonomy/background/memory events;
   - `claw_code`: доступен только при enable path.
8. Все ключевые runtime events уходят в `logs/agent_traces.jsonl` через `agent_os.observability.emit_event`.
9. Benchmark layer читает trace log через `configs/tooling/analyze_benchmark.py` и пишет derived outputs в `docs/ki/benchmark_*`.

## Critical Paths
- `repo_native -> zera-command.sh -> zera_command_runtime.py -> ZeraCommandOS`: рабочий и подтвержден `catalog`/`resolve`.
- `AgentRuntime -> RuntimeRegistry -> agent_os_python`: default path, но functional no-op.
- `T7 override -> zeroclaw`: reachable only when provider enabled/profile present; trace evidence exists.

## Hidden Coupling
- L1 memory injection из `configs/orchestrator/user_profile.json` меняет objective до route/provider selection.
- Benchmark validity зависит не от suite semantics, а от parser behavior в `analyze_benchmark.py`.
- Workflow control plane зависит от `.agent/config/workflow_sets.active.json`, но сами workflow assets отсутствуют.
- Operator-side Hermes/Gemini config уже содержит repo-semantics contract и влияет на live behavior вне git tree.

## Fallback Paths
- Command-level fallback: в `zera_command_registry.yaml` большинство команд деградирует в `zera:plan` или `zera:critic`.
- Runtime-level fallback: `RuntimeRegistry.resolve()` строит fallback chain из config, но provider может быть задекларирован и не зарегистрирован кодом.
- Source-tier fallback: capability promotion может быть заблокирован `source_trust_policy.yaml`, forcing default provider/profile reset.

## Hidden Behavior / Shadow Rules
- `agent_os_python` пишет `verification_result` со `status=ok`, хотя `verification_status=not-run`.
- Persona mode selection остаётся keyword-based (`persona_mode_router.py`), а не evidence-based.
- Background jobs и autonomy decisions observable главным образом через `zeroclaw`; default provider этого слоя не реализует.

## Unconsumed or Weakly Consumed Fields
- `prompt_assembly.yaml` описывает persona assembly, но прямой runtime-consumer в найденном пути не выявлен.
- Большая часть `persona_eval_suite.json` не исполняется как formal harness; `persona_eval.py` использует heuristic token checks.
- `runtime_providers.json` поле `mlx_lm` не потребляется `RuntimeRegistry`.
