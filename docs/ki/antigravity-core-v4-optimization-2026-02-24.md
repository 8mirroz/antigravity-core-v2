# KI_CAPTURE_ANTIGRAVITY_CORE_V4_OPTIMIZATION_2026-02-24

## Context
- task_id: f474523b-d12e-4149-9d37-2a3e96b6caf8
- task_type: T4 (Architect)
- complexity: C4 (Complex)
- model_tier: Swarm (v3 Free-First build)
- workflow: swarm

## Problem
- symptom: Massive context bloat (over 20k tokens for simple tasks), brittle workflows breaking on model API changes, inconsistent routing enforcement.
- impact: Reduced reasoning capacity of smaller models due to context noise; frequent workflow maintenance required.
- trigger: Discovery during generic system audit that `GLOBAL_RULE_RU.md` and `.agent/workflows/` were growing too large and hardcoded to specific model providers (deepseek, gemini).

## Root Cause
- technical_cause: Static Markdown files used for both declarative rules and logical routing matrices. Lack of abstraction layer between "Role" (Orchestrator, Builder) and "Specific Model" (DeepSeek V3, Gemini Flash).
- process_cause: "Add-only" rule maintenance without pruning or move to programmatic structures.

## Fix / Decision
- summary: Implemented **Antigravity Config Engine v4**:
  1. **3-Tier Layered Configuration Model**: Split into L0 (Global Governance), L1 (Orchestrator Matrix - YAML), and L2 (Domain Context - On-demand).
  2. **Model Aliasing**: Replaced hardcoded strings in `.agent/workflows/*` with environmental aliases (`$AGENT_MODEL_COUNCIL_PRIMARY`, etc.).
  3. **Programmatic Orchestrator Config**: Created `configs/orchestrator/router.yaml` and `models.yaml` as machine-readable sources of truth.
  4. **API-Driven Context Engine**: Built `mcp-antigravity-context` MCP server to serve rule context on-demand via `get_antigravity_context` tool.
- rejected_alternatives: 
  - Simply splitting Markdown files: (Rejected: wouldn't solve model hardcoding).
  - Using shell environment variables only: (Rejected: harder to maintain across different terminals/IDEs without central YAML).

## Verification
- commands: 
  - `npm run build` in `repos/packages/mcp_context/` (Successful compilation)
  - `python3 scripts/routing_consistency_checker.py` in `agent-os` (Confirmed C1-C5 and T1-T7 mapping success)
  - `python3 scripts/repo_memory_catalog.py refresh` (Updated navigation maps for new packages)
- expected_result: Zero hardcoded model names in `.agent/workflows`, machine-readable routing matrix.
- actual_result: Successfully migrated `multi-agent-routing-v3-free-first.md` and `triage.md`. Established `router.yaml`.

## Reusable Pattern
- pattern_file: `docs/patterns/PATTERN_MODEL_ALIASING_V4_2026-02-24.md`
- applicability: Critical for all multi-agent systems requiring decoupled model selection and tiered cost management.
- constraints: Requires correctly mapped `$AGENT_MODEL_*` variables in local IDE or `models.yaml`.

## Policy / Routing Implications
- rules_affected: `GLOBAL_RULE_RU.md` (Cleaned up), `TASK_ROUTING.md` (Deprecated in favor of `router.yaml`).
- skills_affected: All agents must now use `mcp-antigravity-context` to retrieve specific workflow constraints.
- mcp_profile_affected: Added `mcp-antigravity-context` to `core` and `swarm` profiles.
- model_routing_affected: Transitioned from hardcoded DeepSeek/Gemini selection to Tier-based routing.

## Follow-ups
- backlog_items: 
  - Full cleanup of all secondary workflows using hardcoded names.
  - Implement dynamic fallback rotation in the `mcp-antigravity-context` tool based on model uptime.
- priority: P1
