# Eggent Pack MVP Integration Guide (Agent OS)

## Scope
This guide describes how to use `antigravity_eggent_pack` as a compatibility profile in `agent-os` runtime.

## Source of Truth
- Primary runtime routing remains:
- `configs/orchestrator/router.yaml`
- `configs/orchestrator/models.yaml`
- Eggent compatibility assets are loaded from:
- `docs/antiq-v3/antigravity_eggent_pack`

## Environment
Required/optional environment variables:
- `EGGENT_PACK_ROOT` (optional)
- Default: `docs/antiq-v3/antigravity_eggent_pack`
- `AGENT_OS_EGGENT_STRICT` (reserved for stricter enforcement, default `true`)
- Memory backend (optional):
- `MEMORY_BACKEND=jsonl|memu_cloud`
- `MEMORY_FILE_PATH` (for `jsonl`)
- `MEMU_API_KEY` + related `MEMU_*` vars (for `memu_cloud`)

## New CLI Commands

### 0) One-Command Auto Flow (recommended)
```bash
python3 repos/packages/agent-os/scripts/swarmctl.py eggent-auto \
  --task-spec task-spec.json \
  --signals 'build_failed,tests_failed_twice' \
  --attempts-worker 1 \
  --attempts-specialist 0
```

What it does automatically:
- route TaskSpec
- apply design guard for T6 tasks
- compute escalation decision
- persist snapshots under `eggent:*`

### 1) Route TaskSpec
```bash
python3 repos/packages/agent-os/scripts/swarmctl.py eggent-route \
  --task-spec '{"task_id":"t1","area":"ui","risk":"low","scope":"single_file","complexity":"trivial","requires_reasoning":false,"requires_accuracy":true}'
```

Returns:
- `task_type`, `complexity_tier`, `execution_role`
- `primary_model`, `fallback_chain`
- `route_reason`, `routing_source`
- `memory_snapshot` under `eggent:runs:*`

### 2) Validate Profile (CI-friendly)
```bash
python3 repos/packages/agent-os/scripts/swarmctl.py eggent-validate
```

Optional custom pack location:
```bash
python3 repos/packages/agent-os/scripts/swarmctl.py eggent-validate --pack-root /abs/path/to/antigravity_eggent_pack
```

Returns:
- `status`, `strict_mode`, `pack_root`
- `profile_checks` and `design_checks`

### 3) Escalation Decision
```bash
python3 repos/packages/agent-os/scripts/swarmctl.py eggent-escalate \
  --task-spec task-spec.json \
  --signals 'build_failed,tests_failed_twice' \
  --attempts-worker 3 \
  --attempts-specialist 0
```

Returns:
- `next_role`, `reason`, `attempt_counters`
- `allowed_actions` for supervisor phase
- `memory_snapshot` under `eggent:escalation:*`

### 4) Isolated Design Routing
```bash
python3 repos/packages/agent-os/scripts/swarmctl.py eggent-design-route \
  --task-spec task-spec-ui.json
```

Returns:
- `design_contour`, `design_role`, `design_task_kind`
- `token_policy_hash`, `violations`
- `memory_snapshot` under `eggent:design:*`

## End-to-End Flow (MVP)
1. Build `TaskSpec` from CI task metadata.
2. Call `eggent-route`.
3. Execute code work in selected lane/model.
4. Analyze build/test/runtime signals.
5. Call `eggent-escalate` for next-hop role decision.
6. For T6/UI work, call `eggent-design-route` and enforce design contour policy.
7. Persist snapshots in memory (`eggent:*`) for traceability.

## Notes
- Upstream `eggent` repository is not imported as runtime dependency in MVP.
- Existing `swarmctl route` and `resolve_route_context(...)` remain available and unchanged.
- `swarmctl doctor` may fail if workspace has unrelated skill/workflow drift.
