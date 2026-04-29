# KI_CAPTURE_ANTIGRAVITY_V3_1_SYNC_AND_QWEN_INTEGRATION_2026-02-22

## Context
- task_id: f14540
- task_type: T4 (Integration) / T7 (Refactor)
- complexity: C4/C5
- model_tier: Swarm/Premium
- workflow: multi-agent-routing-v3.1

## Problem
- symptom: 
  1. `QWEN.md` context was in root directory (violation of hygiene).
  2. `qwen-2.5-coder-32b-instruct` was missing in gateway/direct lists within `model_providers.json`.
  3. `.gitignore` was absent in a codebase containing `.env` and `test_venv/`.
- impact: 
  - High probability of secret leaking.
  - Inconsistent model behavior when routing to "free" tier.
  - Increased cognitive load for agents due to root-level clutter.
- trigger: Final system audit for v3.1 upgrade.

## Root Cause
- technical_cause: Decentralized configuration (providers vs routing vs agent_context) leads to desynchronization when adding new providers.
- process_cause: Lack of a "Canonical Integration Checklist" for new context agents.

## Fix / Decision
- summary: 
  - Relocated `QWEN.md` to `configs/rules/`.
  - Full synchronization of `qwen_context_agent.json`, `model_routing.json`, and `model_router.yaml`.
  - Added `QWEN.md` to mandatory reading sequence (point 8) in `RULES.md`.
  - Created standard `.gitignore` for Mac/Node/Python environments.
- rejected_alternatives: Keeping `QWEN.md` in root for "visibility" (rejected due to noise and hygiene standards).

## Verification
- commands: 
  - `grep "configs/rules/QWEN.md" .agent/config/model_router.yaml` ➔ Expect match.
  - `python3 -c "import json; json.load(open('configs/tooling/model_routing.json'))"` ➔ Expect 0 errors.
- expected_result: All paths relative to root or absolute matching the canonical tree.
- actual_result: Done and verified.

## Reusable Pattern (optional)
- pattern_file: `docs/patterns/PATTERN_CANONICAL_AGENT_INTEGRATION_2026-02-22.md`
- applicability: Adding any new specialized agent context (e.g., DeepSeek Context, Llama Context).
- constraints: Must follow `WORKSPACE_STANDARD.md` naming conventions.

## Policy / Routing Implications
- rules_affected: `RULES.md` (mandatory reading updated).
- skills_affected: All agents using `subagent-driven-development`.
- mcp_profile_affected: `core`, `swarm`.
- model_routing_affected: `free` tier now consistently routes to Qwen Coder for T1-T3.

## Follow-ups
- backlog_items: Automated `drift-validator` check for context file existence.
- priority: P1
