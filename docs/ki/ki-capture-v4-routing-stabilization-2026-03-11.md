# KI_CAPTURE_V4_ROUTING_STABILIZATION_2026-03-11

## Context
- task_id: 71dbb94b-bbc7-42a5-b857-069f0b7daeee
- task_type: REF (Refactoring / Stabilization)
- complexity: C3/C4
- model_tier: specialist
- workflow: quality

## Problem
- symptom: 18 pre-existing tests failing in `agent-os` after transitioning to v4 routing architecture, along with missing `agent_os.exceptions` module and CLI structure mismatches (`KeyError: 'escalated_tier'`).
- impact: Integration and deployment of `agent-os` was blocked due to failing test suite.
- trigger: Transition from v3 file-based (`model_routing.json`) routing to v4 `UnifiedRouter` and `ModelRouter` standards, coupled with removal of legacy error objects.

## Root Cause
- technical_cause: 
  1. `__init__.py` and runtime components still referenced the deleted `errors` module instead of `exceptions`.
  2. `EggentRouterAdapter` and `swarmctl` were expecting legacy dict structures (e.g., missing top-level `escalated_tier` or incorrect budget enforcement logic).
  3. `model_router.py` lost environment variable whitelisting (`_ALLOWED_ENV_PREFIXES`), breaking security tests.
- process_cause: Incomplete deprecation of v3 contracts during the v4 routing upgrade, leaving mismatched interfaces across tools and routing adapters.

## Fix / Decision
- summary:
  1. Renamed all `errors` imports to `exceptions.py`.
  2. Aligned `UnifiedRouter.route` and `ModelRouter.escalate` outputs to include flattened `escalated_tier` and backwards compatibility parameters (`complexitiy` positional args).
  3. Restored `_expand_env_vars` and whitelists in `ModelRouter` for security tests.
  4. Adjusted `test_model_router.py` to directly test the v4 routing logic instead of relying on legacy JSON fixtures.
  5. The User additionally integrated `LoopGuard`, `ApprovalEngine`, `StopController`, and `RiskClassifier` into the legacy edge runtime provider and built corresponding CLI commands in `swarmctl.py`, aligning with full autonomy guardrails.
- rejected_alternatives: Hardcoding v3 JSON files back into the repo. Instead, tests were rewritten to assert against v4 APIs.

## Verification
- commands: `pytest tests/`
- expected_result: 100% pass rate.
- actual_result: 183 passed, 5 skipped. Exit code 0.

## Reusable Pattern (optional)
- pattern_file: N/A
- applicability: Migrating legacy v3 dict-based router tests to v4 architecture.
- constraints: Tests MUST use `UnifiedRouter` for budget limits rather than relying exclusively on the legacy `ModelRouter` layer.

## Policy / Routing Implications
- rules_affected: Routing is now entirely driven by code/v4 config rather than `configs/tooling/model_routing.json`.
- skills_affected: All CLI scripts using `cmd_eggent_auto` must handle `escalated_tier` correctly natively.
- mcp_profile_affected: None directly.
- model_routing_affected: v4 paths now properly execute escalation logic with exact reasons preserved.

## Follow-ups
- backlog_items: Clean up any remaining legacy references to `model_routing.json` across other workspaces if applicable.
- priority: P2
