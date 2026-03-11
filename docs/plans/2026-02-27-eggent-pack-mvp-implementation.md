# Implementation Plan - Eggent Pack MVP Integration

Goal: integrate `docs/AntiQ v3/antigravity_eggent_pack` as a compatibility layer on top of `agent-os` without runtime dependency on upstream Eggent.

## User Review Required
- [ ] Confirm command names: `eggent-route`, `eggent-escalate`, `eggent-design-route`
- [ ] Confirm memory namespaces: `eggent:runs:*`, `eggent:escalation:*`, `eggent:design:*`
- [ ] Confirm no `git submodule` and no direct runtime import from upstream Eggent in MVP

## Proposed Changes

### Phase 1 - Core Routing Adapter

#### [NEW] `repos/packages/agent-os/src/agent_os/eggent_contracts.py`
- [x] Add `TaskSpecV1` with strict enum/required-field validation.
- [x] Add `EggentRouteDecisionV1` output contract.
- [x] Add deterministic `from_dict()` validation errors.

#### [NEW] `repos/packages/agent-os/src/agent_os/eggent_profile_loader.py`
- [x] Load pack files: `task_spec.schema.json`, `model_routing_matrix.json`, `escalation_rules.yaml`, `agent_loop_config.json`, `router_logic.md`.
- [x] Validate required sections and keys.
- [x] Add design-profile loader for design contour assets.

#### [NEW] `repos/packages/agent-os/src/agent_os/eggent_router_adapter.py`
- [x] Map `TaskSpecV1 -> task_type(T1..T7)` deterministically.
- [x] Map `TaskSpecV1 -> complexity(C1..C5)` with risk/reasoning boosts.
- [x] Call existing `ModelRouter.route(...)` and compose explainable `route_reason`.

#### [MODIFY] `repos/packages/agent-os/scripts/swarmctl.py`
- [x] Add `eggent-route` subcommand.
- [x] Support `--task-spec` as inline JSON or JSON file path.
- [x] Return machine-readable JSON suitable for CI.

#### [NEW] `repos/packages/agent-os/tests/test_eggent_router_adapter.py`
- [x] Add contract validation tests and profile-loader tests.
- [x] Add deterministic mapping tests.
- [x] Add CLI integration tests for `ui`, `backend`, `infra`.

### Phase 2 - Escalation + Memory

#### [NEW] `repos/packages/agent-os/src/agent_os/eggent_escalation.py`
- [x] Add state machine `worker -> specialist -> supervisor`.
- [x] Handle pack signals and attempt limits.
- [x] Return `next_role`, `reason`, counters, `allowed_actions`.

#### [MODIFY] `repos/packages/agent-os/src/agent_os/memory_store.py`
- [x] Add namespaced key helper for `runs|escalation|design`.
- [x] Add `record_eggent_snapshot(...)` helper preserving existing API.

#### [MODIFY] `repos/packages/agent-os/scripts/swarmctl.py`
- [x] Add `eggent-escalate` subcommand.
- [x] Support `--signals`, `--attempts-worker`, `--attempts-specialist`, `--current-role`.
- [x] Persist escalation snapshots into `eggent:escalation:*`.

#### [NEW] `repos/packages/agent-os/tests/test_eggent_escalation.py`
- [x] Add transition tests for limits/signals/fail-safe.
- [x] Add memory namespace tests for `jsonl` and `memu_cloud` backends.
- [x] Add CLI test for escalation after 3 worker failures.

### Phase 3 - Design Contour Isolation

#### [NEW] `repos/packages/agent-os/src/agent_os/eggent_design_guard.py`
- [x] Load `design_routing.json`, `design_agent_rules.md`, `visual_tokens.json`.
- [x] Enforce T6 design contour isolation from backend lanes.
- [x] Add deterministic `token_policy_hash` and rule/token checks.

#### [MODIFY] `repos/packages/agent-os/scripts/swarmctl.py`
- [x] Add `eggent-design-route` subcommand.
- [x] Return `design_contour`, `design_role`, `design_task_kind`, `token_policy_hash`, `violations`.
- [x] Persist design snapshots into `eggent:design:*`.

#### [NEW] `repos/packages/agent-os/tests/test_eggent_design_guard.py`
- [x] Add isolation and deterministic-hash tests.
- [x] Add missing-token rejection test.
- [x] Add CLI integration tests for `ui_component`, `animation`, `design_system_change`.

### Documentation

#### [NEW] `docs/guides/EGGENT_PACK_MVP_INTEGRATION_2026-02-27.md`
- [x] Add setup env and CLI usage.
- [x] Add end-to-end flow example.

#### [MODIFY] `docs/AntiQ v3/antigravity_eggent_pack/README.md`
- [x] Add `agent-os` compatibility section.
- [x] Add quickstart with `swarmctl eggent-*` commands.

## Rollback Plan
- [ ] If `eggent-route` causes instability, revert to `swarmctl route` and disable calls to `eggent-*` commands.
- [ ] If escalation snapshots are noisy, keep commands and disable memory writes by temporary patch in `_record_eggent_snapshot` call sites.
- [ ] If design contour blocks expected tasks, run with `swarmctl eggent-route` only and bypass `eggent-design-route` in CI.

## Verification Plan

### Automated Tests
- [x] `python3 -m unittest repos/packages/agent-os/tests/test_eggent_router_adapter.py`
- [x] `python3 -m unittest repos/packages/agent-os/tests/test_eggent_escalation.py`
- [x] `python3 -m unittest repos/packages/agent-os/tests/test_eggent_design_guard.py`
- [x] `python3 -m unittest repos/packages/agent-os/tests/test_model_router.py`
- [x] `python3 -m unittest repos/packages/agent-os/tests/test_swarmctl_doctor.py`

### Manual Verification
- [ ] Run `swarmctl eggent-route` with UI/Backend/Infra TaskSpec and inspect JSON.
- [ ] Run `swarmctl eggent-escalate` with retry and signal combinations.
- [ ] Run `swarmctl eggent-design-route` and ensure design role isolation.
- [ ] Check memory writes under `eggent:*` keys.
- [ ] Verify CI path `TaskSpec -> route -> execute -> analyze -> escalate`.

## Notes
- `swarmctl doctor` can still fail in this workspace because of pre-existing skill/workflow drift unrelated to this MVP implementation.
