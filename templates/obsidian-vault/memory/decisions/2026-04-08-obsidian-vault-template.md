---
created: 2026-04-08
type: adr
status: accepted
task_id: OBSIDIAN-VAULT-TEMPLATE
complexity: C3
decision_by: agent
reviewed_by: pending
tags: [adr, obsidian, knowledge-management, vault]
supersedes: 
superseded_by:
---

# ADR: Obsidian Vault Template as Knowledge Bridge

> [!info] Metadata
> **Date:** 2026-04-08
> **Status:** Accepted
> **Task:** OBSIDIAN-VAULT-TEMPLATE

## Context

The integration plan (`docs/plans/2026-obsidian-integration-plan.md`) defined a 4-phase approach for connecting Obsidian vault with the agent system. However, the vault structure, plugin configs, Templater templates, and Dataview queries were never materialized.

Without a ready-to-use vault template:
- Agents can't write back to vault (no structure)
- No Templater templates for design capture
- No Dataview queries for pattern discovery
- No Canvas graphs for knowledge visualization

## Decision

Create a complete Obsidian vault template at `templates/obsidian-vault/` that includes:

1. **Plugin configurations** — Smart Connections, Templater, Dataview, Calendar
2. **Templater templates** — Design system, session retro, ADR, pattern (4 types)
3. **Dataview queries** — 15+ reusable queries for analytics
4. **Canvas knowledge graph** — Design system evolution visualization
5. **Sample content** — 7 validated patterns, 1 decision, 1 session retro, MASTER.md
6. **Setup scripts** — setup_vault.sh, obsidian_health.py
7. **Integration** — sync_vault.sh updated with `--from-template` mode
8. **Bootstrap** — bootstrap_project.sh for full project creation

## Alternatives Considered

| Alternative | Pros | Cons | Why Rejected |
|-------------|------|------|--------------|
| Manual vault setup | Full control | Error-prone, not reproducible | Template ensures consistency |
| Symlink docs/ → vault/ | Simple | No plugin configs or templates | Missing Templater/Dataview |
| Use existing vault tools | Leverage ecosystem | None designed for agent workflows | Need custom templates for agent write-back |

## Consequences

### Positive
- One-command vault setup: `bash templates/obsidian-vault/scripts/setup_vault.sh`
- Health check: `python3 templates/obsidian-vault/scripts/obsidian_health.py`
- Full project bootstrap: `bash scripts/bootstrap_project.sh --name my-app --bundle full`
- Agent write-back has defined structure and frontmatter schema
- Pattern discovery via Dataview queries
- Knowledge visualization via Canvas graphs

### Negative
- Vault template maintenance adds overhead
- Templater requires Obsidian app running (not headless-compatible)
- Dataview queries only work inside Obsidian (no external API)

### Risks
- Smart Connections MCP requires running Obsidian → Mitigated with obsidian-disk (headless) fallback
- Template drift from actual vault usage → Mitigated with version control
- Large vault indexing performance → Mitigated with folder exclusions

## Compliance

- [x] Vault structure created
- [x] Plugin configs created
- [x] 4 Templater templates created
- [x] 15+ Dataview queries created
- [x] Canvas graph created
- [x] 7 sample patterns created
- [x] Setup scripts created
- [x] Health check created
- [x] Bootstrap script updated
- [x] sync_vault.sh updated
- [x] .env.example updated
- [x] Templates README updated

## Related

- [[MASTER]] — Design system in vault
- [[P-DESIGN-VAULT-BRIDGE]] — The loop this enables
- [[2026-04-08-design-system-v3]] — Related ADR

## Notes

This decision completes Phase 1 of the Obsidian integration plan. Phases 2-4 (semantic layer, write-back, routing optimization) are now actionable with this template in place.
