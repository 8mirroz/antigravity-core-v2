# Efficiency & Stability Growth Roadmap

## Current Baseline (2026-04-29)

- Risk Score: `75/100` (High)
- Primary risk: MCP policy parity (`92/100`)
- Stable area: core routing tests (`42 passed`)
- Main issues:
  - MCP inline secrets
  - connector policy drift
  - modular loading test mismatch
  - validation env gap (`PyYAML`)
  - AntiQ migration ambiguity (`D + ??`)

## North Star

Build a deterministic, risk-aware, phase-aware workflow where every change is:
1. classified,
2. scoped,
3. validated,
4. logged,
5. reversible.

---

## Phase 0 — Freeze & Recovery Baseline

**Goal:** isolate P0 scope and guarantee rollback.

**Required outputs**
- recovery snapshot
- diff classification
- P0 patch queue
- generated/runtime inventory

**Commands**
```bash
git status --short
git diff --stat
git diff --name-status
git ls-files --deleted
git ls-files --others --exclude-standard
```

**Exit criteria**
- rollback path exists
- P0 files are identified
- no unknown critical untracked files

---

## Phase 1 — P0 Security & Policy Stabilization

**Goal:** eliminate security/policy blockers.

**Scope**
- MCP secrets hardening (`env_ref_only`, no inline keys)
- restore connector policy SoT
- align `ConnectorGater` + registry + loader
- rerun MCP consistency checks

**Minimum gates**
```bash
python3 repos/packages/agent-os/scripts/mcp_profile_consistency_checker.py --json
python3 scripts/internal/validate_global_configs.py
```

**Exit criteria**
- inline secrets = `0`
- missing connector policy files = `0`
- MCP parity risk `<= 30`

---

## Phase 2 — Deterministic Validation

**Goal:** make validation reproducible and migration deterministic.

**Scope**
- fix `test_modular_loading.py` vs current API
- formalize `PyYAML` in runtime env
- finalize AntiQ migration as `git rename` (avoid `D + ??` for same content)
- enforce config validation gate

**Core verification**
```bash
pytest -q \
  repos/packages/agent-os/tests/test_routing_vector.py \
  repos/packages/agent-os/tests/test_workflow_router.py \
  repos/packages/agent-os/tests/test_risk_and_observability.py \
  repos/packages/agent-os/tests/test_registry.py \
  repos/packages/agent-os/tests/test_config_validation.py \
  repos/packages/agent-os/tests/test_modular_loading.py

python3 scripts/internal/validate_global_configs.py
```

**Exit criteria**
- routing/config/modular tests pass
- no rename ambiguity
- validation works in project env

---

## Phase 3 — Phase-Aware Review Workflow

**Goal:** stop full-scope review for every diff.

**Additions**
- change classifier (`security`, `config-policy`, `routing-core`, `mcp-profile`, `memory`, `docs-migration`, `runtime-generated`, `tests-only`)
- stage classifier (`S0`..`S4`)
- risk matrix driven review depth
- selective test map by change type
- standard patch report format

**Exit criteria**
- every diff maps to minimal sufficient gates
- P0/P1 changes auto-escalate
- low-risk diffs avoid unnecessary full regression

---

## Phase 4 — Runtime Fallback Stability

**Goal:** prevent optional connector failures from breaking workflows.

**Additions**
- required/optional/experimental connector separation
- connector fallback matrix
- degraded mode behavior
- connector decision logging

**Exit criteria**
- optional connector failure does not crash workflow
- required connector without policy is blocked
- connector decisions are traceable

---

## Phase 5 — Efficiency Optimization

**Goal:** reduce latency/tokens without missing critical risks.

**Additions**
- test impact analysis
- validation result cache
- cheap vs expensive gate split
- model routing by task class
- context budget policy

**Exit criteria**
- fewer unnecessary full regressions
- lower review latency
- P0 miss rate remains zero

---

## Phase 6 — Observability Dashboard

**Goal:** detect drift/degradation early.

**Track events**
- `diff_classified`
- `risk_score_calculated`
- `gate_started|passed|failed`
- `connector_policy_decision`
- `secret_scan_result`
- `fallback_triggered`
- `rollback_available`

**Exit criteria**
- all gates emit events with trace id
- P0 detection time <= 1 minute
- rollback visibility = 100%

---

## Phase 7 — Controlled Self-Improvement

**Goal:** improve from failures without unsafe autonomy.

**Auto-improvable**
- test selection mappings
- known failure signatures
- report templates
- non-critical checklist ordering

**Approval-required**
- security policy
- connector allowlist/permissions
- memory write policy
- privileged model routing
- production deployment gates

**Exit criteria**
- repeated failures decrease
- unsafe auto-modification attempts = 0
- critical policy changes always gated

---

## Priority Execution Order

1. Freeze + snapshot
2. P0.1 MCP secrets hardening
3. P0.2 connector suite parity
4. MCP checker rerun
5. `PyYAML` / validation env readiness
6. modular loading tests fix
7. AntiQ rename normalization
8. phase-aware review/debug workflow
9. selective test engine
10. observability events

## Hard Constraints

- no broad refactor before P0 closure
- do not mix security + migration + test alignment in one patch
- no commit with inline secrets
- no uncontrolled root-level structure changes
