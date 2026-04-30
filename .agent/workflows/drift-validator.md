---
description: Read-only integrity validation for skills, routing, and MCP profile consistency
---

# Drift Validator Workflow (Agent OS v3 bootstrap-safe)

**Goal:** проверить консистентность конфигов и активного набора skills без изменения файлов.

## Scope (read-only)
- Skills: `configs/skills/ACTIVE_SKILLS.md` ↔ `.agent/skills/*`
- Routing: `configs/tooling/model_routing.json` ↔ `.agent/config/model_router.yaml` ↔ `configs/tooling/model_providers.json`
- MCP: `configs/tooling/mcp_profiles.json` ↔ local MCP config (если доступен)

## Commands
```bash
python3 repos/packages/agent-os/scripts/skill_drift_validator.py
python3 repos/packages/agent-os/scripts/routing_consistency_checker.py
python3 repos/packages/agent-os/scripts/mcp_profile_consistency_checker.py
```

## Output
- JSON or text report with:
  - `OK` findings
  - `WARN` drifts
  - `ERROR` blocking inconsistencies
  - `diff-spec` proposals (no direct apply)

## Guardrails
- Never modify files.
- Never print secret values from local configs.

