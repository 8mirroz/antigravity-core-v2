---
type: project
status: active
created: 2026-04-10
updated: 2026-04-10
project: hermes
tier: C3
tags: [project, hermes, mcp, profiles]
related: [antigravity-core]
---

# Project: Hermes Profile System

## Current State

**Status:** active
**Stage:** post-consolidation, stable
**Last worked:** 2026-04-09

## Objective

Hermes manages MCP server profiles and agent identity portability across environments. Consolidates profile configs, handles region-aware provider selection, and syncs agent identity.

## Architecture / Approach

- Profile configs: `configs/adapters/hermes/`
- Identity portability: `configs/global/identity_portability.yaml`
- Sync script: `scripts/hermes/hermes-sync-config.sh`
- MCP profiles: `configs/tooling/mcp_profiles.json`

## Recent Progress

- 2026-04-09: Profile consolidation completed — see [[knowledge/ki/HERMES_PROFILE_CONSOLIDATION_2026-04-09]]
- 2026-04-10: Obsidian MCP servers added to `research`, `knowledge`, `architect`, `swarm` profiles

## Active Blockers

- [ ] `obsidian-semantic` requires running Smart Connections plugin — headless fallback is `obsidian-disk`

## Next Actions

- [ ] Validate MCP profile routing after VAULT_PATH fix
- [ ] Test `obsidian-disk` server with corrected vault path

## Related

- [[knowledge/ki/HERMES_PROFILE_CONSOLIDATION_2026-04-09]]
- [[knowledge/ki/KI_CAPTURE_HERMES_MCP_ACCESS_2026-04-10]]
- [[01_Projects/antigravity-core]]
