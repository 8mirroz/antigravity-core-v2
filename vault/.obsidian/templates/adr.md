---
created: "<% tp.date.now("YYYY-MM-DD") %>"
type: adr
status: "<% tp.system.prompt("Status: proposed | accepted | deprecated | superseded") %>"
task_id: "<% tp.system.prompt("Task ID") %>"
complexity: "<% tp.system.prompt("Complexity: C1 | C2 | C3 | C4 | C5") %>"
decision_by: agent
reviewed_by: human
tags: [adr, decision, "<% tp.date.now("YYYY-MM") %>"]
supersedes: 
superseded_by: 
---

# ADR: <% tp.system.prompt("Decision title") %>

> [!info] Metadata
> **Date:** <% tp.date.now("YYYY-MM-DD") %>
> **Status:** <% tp.system.prompt("Status") %>
> **Task:** <% tp.system.prompt("Task ID") %>

## Context

<!-- What problem are we solving? What constraints exist? -->

## Decision

<!-- What did we decide? Be specific. -->

## Alternatives Considered

| Alternative | Pros | Cons | Why Rejected |
|-------------|------|------|--------------|
| Option A | | | |
| Option B | | | |

## Consequences

### Positive
- 

### Negative
- 

### Risks
- 

## Compliance

- [ ] Tests pass
- [ ] Docs updated
- [ ] Vault synced
- [ ] Pattern registered

## Related

- [[related-adr]]
- [[design-decision]]
- [[session-retro]]

## Notes

<!-- Any additional context -->
