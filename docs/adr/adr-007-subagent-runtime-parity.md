# ADR-007: Parent/Child Subagent Runtime Parity

## Статус
Proposed

## Контекст (Context)
Внешняя система, которую нужно воспроизвести в Antigravity, опирается не просто на набор ролей или handoff-документов, а на полноценный runtime-контракт parent/child execution:

- capability modes как жёсткие фильтры инструментов;
- изоляция записи через отдельный worktree/apply-контур;
- ограничение глубины делегации;
- resume дочерней сессии того же типа;
- наследование MCP-политик от parent;
- parallel fan-out в пределах одного parent turn;
- возврат краткого handoff summary вместо полного лога;
- persistence child session под parent task;
- явная parent policy: когда делегировать, как брифовать, когда не ждать idle;
- UI-поверхность со списком tasks и отдельным child transcript.

Текущее состояние `antigravity-core` покрывает только часть этого контракта:

1. Governance и routing уже есть:
   - `configs/agents/AGENTS.md`
   - `configs/orchestrator/role_contracts/*.yaml`
   - `configs/tooling/autonomy_policy.yaml`
   - `configs/tooling/handoff_contract.json`
   - `configs/registry/workflows/path-swarm.yaml` через `RegistryWorkflowResolver`
2. `agent_runtime.py` уже умеет:
   - определять lane, mode, provider, workflow context;
   - навешивать quality gates;
   - отправлять background jobs;
   - публиковать trace events.
3. В workflow metadata уже есть handoff depth и summary-oriented visibility:
   - trace examples показывают `handoff.max_depth: 2`;
   - route decisions already carry `operator_visibility: "summary"`.
4. Но нет главного: канонического child-task runtime в `agent-os`.
   - `subagent-driven-development` и `dispatching-parallel-agents` пока являются только skill-level инструкциями.
   - `hermes-suite/hermes-subagents/subagent_manager.py` умеет запускать subprocess child agents, но это отдельный контур без capability sandbox, worktree isolation, MCP inheritance, resumable child sessions и общего trace/governance контракта.

Итог: в Antigravity уже есть control-plane вокруг делегации, но нет runtime-механизма самой делегации на уровне, сопоставимом с целевой системой.

## Решение (Decision)
Сделать `agent-os` каноническим parent/child runtime для subagents и считать текущие YAML contracts, skills и workflow registry управляющим слоем над ним.

### 1. Каноническая единица делегации
Ввести явный `child task` как runtime-объект, а не как неформальный handoff.

Минимальные поля child task:
- `child_id`
- `parent_run_id`
- `role`
- `mode`
- `objective`
- `context_packet`
- `tool_policy`
- `mcp_policy`
- `workspace_policy`
- `depth`
- `status`
- `resume_token`

### 2. Capability modes как hard tool filters
Mode must stop being advisory only.

Каждый child запускается в одном из режимов:
- `explore`: read-only retrieval/research/summarization
- `worker`: bounded write execution
- `review`: read-only verification and critique

`configs/tooling/autonomy_policy.yaml` и capability sandbox остаются SoT, но runtime обязан материализовать это в реальный allowlist/denylist инструментов для child task.

### 3. Workspace isolation обязателен для write-capable children
Для `worker` child запрещается shared-write в parent workspace.

Политика:
- `explore` и `review`: ephemeral read-only context, без write tools;
- `worker`: isolated git worktree или эквивалентный write sandbox;
- merge/apply обратно только через parent-controlled apply step.

Это убирает race conditions при fan-out и согласует runtime с уже существующим skill `using-git-worktrees`.

### 4. Depth limit по умолчанию ужесточается
Для первого production варианта вводится:
- default `max_depth = 1`
- child не может spawn child по умолчанию
- любое расширение глубины требует явного policy override и trace evidence

Это строже текущего handoff `max_depth: 2` и ближе к безопасному MVP, описанному во внешней системе.

### 5. Resume и session persistence
Child task должен иметь долговечный state under parent:
- task spec
- latest summary
- execution status
- resume token / transcript pointer
- produced artifacts

Повторный вызов агента того же role/mode должен резюмировать существующую child session, а не создавать новый контур без необходимости.

### 6. MCP inheritance policy
Child не должен самостоятельно расширять connector surface.

Parent передаёт child только:
- уже разрешённые MCP profiles;
- capability-compatible connector subset;
- feature flags и approval requirements.

Правило: child может сузить доступ, но не расширить его относительно parent.

### 7. Summary handoff, не raw transcript
Return value child task для parent должен быть стандартизован:
- `summary`
- `completed_work`
- `remaining_work`
- `artifacts`
- `risks`
- `verification`
- `next_action`

Полный transcript остаётся observability/debug surface, но не становится основным payload handoff.

### 8. Parallel fan-out только через parent scheduler
Parent остаётся единственной сущностью, которая:
- спаунит детей;
- считает concurrency budget;
- выдаёт workspace leases;
- собирает child outputs;
- принимает final apply/merge decision.

Нельзя позволять child-to-child coordination через shared mutable workspace state.

### 9. UI и trace surface
UI parity не является фазой 0 blocker, но runtime обязан уже на первом этапе публиковать:
- parent/child linkage;
- status per child task;
- child summary;
- child transcript pointer;
- depth and workspace policy;
- tool/mcp policy snapshot.

Первый источник истины для этого слоя: trace events и scheduler state, а не отдельные markdown handoff files.

### 10. Фазирование
Принять трёхфазную реализацию:

1. **Phase A: Runtime contract**
   - child task schema
   - tool policy enforcement
   - depth=1 enforcement
   - summary return contract
2. **Phase B: Isolated execution**
   - worktree-backed worker mode
   - parallel scheduler with leases
   - resumable child sessions
3. **Phase C: Operator surface**
   - parent/child task list
   - transcript viewer
   - retry/resume controls

## Последствия (Consequences)
1. **Положительные**:
   - Делегация перестаёт быть только prompt/skill convention и становится enforceable runtime primitive.
   - Снижается риск параллельных конфликтов записи.
   - Появляется управляемый контракт для subagent fan-out, resume и observability.
   - Текущие role contracts, workflow registry и autonomy policy получают реальный исполнительный слой.
2. **Отрицательные** (компромиссы):
   - Увеличивается сложность `agent-os` runtime.
   - Появляется стоимость на session/state management и worktree lifecycle.
   - Простые handoff flows станут строже и менее "гибкими" для ad hoc делегации.
3. **Риски**:
   - Если capability filtering останется частично декларативным, система будет выглядеть production-ready, но не будет безопасной фактически.
   - Worktree orchestration может усложнить recovery и cleanup.
   - Несогласованность между `agent-os` и `hermes-suite` создаст второй несовместимый subagent stack.

## Альтернативы (Alternatives Considered)
1. **Оставить текущий skill-driven подход** — отвергнуто: он описывает делегацию, но не обеспечивает runtime isolation, resume, tool filtering и concurrency safety.
2. **Переиспользовать только `hermes-subagents` как есть** — отвергнуто: это subprocess manager без интеграции в `agent-os` governance, workflow registry, capability sandbox и trace contract.
3. **Сразу строить полный UI parity до runtime hardening** — отвергнуто: это создаст красивую оболочку над неканоническим execution layer.
