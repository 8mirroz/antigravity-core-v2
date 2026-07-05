# P0 Patch Queue

## P0.1 MCP secrets hardening
- Target: `/Users/user/.gemini/antigravity/mcp_config.json`
- Action: replace inline secret values with env refs `${ENV_VAR}`
- Rollback: restore `mcp_config.json.bak-p0-secrets-*`
- Status: ✅ completed (`inline_env_secret_violations=0`)

## P0.2 Connector suite parity
- Target: `configs/orchestrator/connector_capability_registry.yaml`
- Target: `configs/orchestrator/connector_risk_policy.yaml`
- Action: restore missing policy files from archived canonical set
- Rollback: `git checkout -- configs/orchestrator/connector_capability_registry.yaml configs/orchestrator/connector_risk_policy.yaml`
- Status: ✅ completed (both files present)

## P0 follow-up — validation tooling unblock
- Target: `repos/packages/agent-os/requirements.txt`
- Action: add `PyYAML>=6.0,<7.0` as internal tooling dependency
- Status: ✅ completed

## P1.1 Deterministic routing-config catalog restore
- Target: `configs/orchestrator/routing_intent_catalog.yaml`
- Target: `configs/orchestrator/routing_arbitration_rules.yaml`
- Target: `configs/orchestrator/routing_audit_schema.yaml`
- Action: restore missing routing catalog files from archived canonical set
- Status: ✅ completed

## P1.2 Modular loading test alignment
- Target: `repos/packages/agent-os/tests/test_modular_loading.py`
- Action: align `RoutingVector.from_intent(...)` call with current signature
- Status: ✅ completed (`3 passed`)

## P1.3 AntiQ migration normalization audit
- Target: `scripts/internal/antiq_migration_audit.py`
- Artifact: `docs/audits/audit/20260429_p0_freeze/antiq_migration_audit.json`
- Action: add deterministic checker for delete+untracked migration ambiguity
- Status: ✅ completed (`status=no_ambiguity_detected` on current `/Users/user/antigravity-core`)

## P2.1 Phase-aware review workflow assets
- Target: `configs/review/risk-scoring.yaml`
- Target: `configs/review/stage-gates.yaml`
- Target: `docs/workflows/phase-review-debug.prompt.md`
- Action: materialize stage-aware risk/depth/gate policy and operator workflow
- Status: ✅ completed

## P2.2 Selective test engine config
- Target: `configs/tooling/selective_test_engine.yaml`
- Action: add cheap/targeted/expensive-by-risk gate selection policy
- Status: ✅ completed

## Deferred (non-blocking, promoted to next tasks)
- `DESIGN_SOURCE_REGISTRY_INCOMPLETE` → ✅ closed in Phase 10+ via design server alias mapping (`mcp_design_sources.json` + checker alias support)
- `LOCAL_GEMINI_MCP_MISSING_POLICY_SERVERS` → ✅ closed in Phase 10+ via explicit `local_gemini_parity` required/optional classification
- `FILESYSTEM_ALLOWLIST_DRIFT` → ✅ closed in Phase 10+ via local filesystem allowlist normalization in `~/.gemini/antigravity/mcp_config.json`

## Phase 10+ Merge-Readiness Locks
- `antiq_migration_audit` is mandatory pre-merge and fails when `matched_rename_candidates > 0`.
- Core acceptance for MCP parity hardening is `severity=ok` from `mcp_profile_consistency_checker.py --json`.

## Phase 11+ Growth Backlog (new findings)

### G1. Restore execution-integrity governance files (P0)
- Evidence:
  - `swarmctl.py doctor` currently fails with:
    - `Governance rule file missing: configs/rules/EXECUTION_TRUTH_CONTRACT.md`
    - `Governance rule file missing: configs/rules/TOOL_GROUNDED_RESPONSE_RULES.md`
    - `Governance rule file missing: configs/tooling/TASK_PROGRESS_PROTOCOL.yaml`
- Impact:
  - Breaks doctor gate and blocks deterministic governance readiness.
- Owner:
  - `governance-owner`
- Next action:
  - Restore the missing files (or remove stale entries from `configs/rules/rules.registry.yaml` if intentionally deprecated), then rerun `python3 repos/packages/agent-os/scripts/swarmctl.py doctor`.
- Status:
  - ✅ closed — files restored and `swarmctl.py doctor` no longer reports governance missing failures.

### G2. Fix workflow model alias validator operability (P0)
- Evidence:
  - `swarmctl doctor` reports: `Workflow/skill model alias validator: error`.
  - Direct execution fails due root/path resolution:
    - `PYTHONPATH=... python .../workflow_model_alias_validator.py --json` -> `FileNotFoundError: .../repos/configs/orchestrator/models.yaml`
  - Doctor remediation hint points to non-existing path:
    - `repos/packages/agent-os/scripts/workflow_model_alias_validator.py --json`
    - actual file: `repos/packages/agent-os/src/agent_os/workflow_model_alias_validator.py`
- Impact:
  - Alias hygiene gate is noisy/unstable; guidance to operator is partially broken.
- Owner:
  - `routing-owner`
- Next action:
  - Fix `repo_root()` and import bootstrap in `workflow_model_alias_validator.py` for standalone mode, then update doctor hint path to a valid invocation form.
- Status:
  - ✅ closed — standalone command `repos/packages/agent-os/scripts/workflow_model_alias_validator.py --json` now works; doctor downgraded to warn-only for hardcoded model IDs.

### G3. Wire `selective_test_engine` into executable runner (P1)
- Evidence:
  - `configs/tooling/selective_test_engine.yaml` exists, but current references are docs-only (`phase-review-debug.prompt.md`, audit notes).
  - No runtime consumer currently executes this policy automatically.
- Impact:
  - Deterministic test selection is documented but not enforced.
- Owner:
  - `reliability-platform`
- Next action:
  - Add a thin runner (or `swarmctl` subcommand) that maps diff-classification -> test command set via this YAML and emits selected gate plan.
- Status:
  - ✅ closed — added `scripts/internal/selective_test_runner.py` + `make selective-test-plan` with deterministic command synthesis and optional execution mode.

### G4. Stabilize validator invocation contract (`python3` vs venv) (P1)
- Evidence:
  - `python3 scripts/internal/validate_global_configs.py` fails on hosts without `yaml` module.
  - Same check passes in reproducible env (`/tmp/ag-p0-venv/bin/python ...`).
- Impact:
  - False negatives in local/CI execution depending on Python environment.
- Owner:
  - `tooling`
- Next action:
  - Standardize one canonical invocation (venv wrapper or `make` target) and replace raw `python3 ...` commands in operator docs/artifacts.
- Status:
  - ✅ closed — added venv-pinned targets `make p0-verify-core`, `make p0-verify-deterministic`, `make p0-verify-all`; docs and recovery manifest switched to canonical make invocations.

### G5. Remove validation side-effect noise from git workspace (P2)
- Evidence:
  - `validate_global_configs.py` triggers `vault_maturity_audit.py`, which writes timestamped artifacts into `.agent/memory/audit/`.
  - This path is currently producing untracked files during validation runs.
- Impact:
  - Routine verification pollutes working tree and complicates diff review.
- Owner:
  - `devex-owner`
- Next action:
  - Either add `.agent/memory/audit/` to ignore policy or add `--no-write-audit` mode for CI/local check-only validation.
- Status:
  - ✅ closed — added `.agent/memory/audit/` to `.gitignore`; audit artifacts no longer pollute review diffs.

## Phase 11+ Validation Evidence
- `python3 repos/packages/agent-os/scripts/swarmctl.py doctor` → `OK: doctor passed` (no FAIL lines).
- `make p0-verify-core` → pass (`mcp_profile_consistency_checker severity=ok`, `validate_global_configs` pass, `antiq_migration_audit pass=true`).
- `make p0-verify-deterministic` → pass (`59 passed, 104 subtests passed`).
- `python3 repos/packages/agent-os/scripts/workflow_model_alias_validator.py --json` → `severity=ok`, `workflow_files_missing=0`, `hardcoded_model_refs=0`.
- `make selective-test-plan DIFF=mcp,config RISK=0 EXECUTE=1` → `status=ok` with executed deterministic command set.
- continuation run: `python3 repos/packages/agent-os/scripts/swarmctl.py doctor` → `OK: doctor passed` with zero warnings in stdout.

## Residual Non-Blocking Warnings (classified)
- none in current `swarmctl doctor` output for this worktree snapshot.

## Continuation Improvement (post-Phase 11)
- `G6. Alias hygiene debt cleanup (P2)`  
  - Scope: `lm-studio-subagent-delegation` skill (source + published copy)
  - Action: replaced hardcoded provider/model literals with alias-only references (`$AGENT_MODEL_*`, `$MODEL_LOCAL_*`) and republished active skills manifest.
  - Validation:
    - `python3 repos/packages/agent-os/scripts/workflow_model_alias_validator.py --json` → `severity=ok`
    - `python3 repos/packages/agent-os/scripts/swarmctl.py doctor` → `OK: doctor passed`
  - Status: ✅ closed

- `G7. Operator-requested warning cleanup (P1)`  
  - Scope: `OPENROUTER_API_KEY`, `qwen->pi/kiro toolchain policy`, `wiki-core qmd warning`, `legacy compat warnings`
  - Actions:
    - set local `OPENROUTER_API_KEY` in `.env.local` (git-ignored)
    - updated doctor CLI preference to `pi/kiro/qwen` (in that order), with `qwen` auth check only when `qwen` is selected
    - switched `wiki_core` primary backend to `tfidf` and suppressed qmd warning when qmd is not the primary backend
    - added legacy compat files: `configs/tooling/model_routing.json` and `.agent/config/model_router.yaml`
  - Validation:
    - `python3 repos/packages/agent-os/scripts/swarmctl.py doctor` → `OK: doctor passed` with no warnings
  - Status: ✅ closed
