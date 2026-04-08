---
created: "<% tp.date.now("YYYY-MM-DD HH:mm") %>"
type: session-retro
task_id: "<% tp.system.prompt("Task ID") %>"
complexity: "<% tp.system.prompt("Complexity: C1 | C2 | C3 | C4 | C5") %>"
task_type: "<% tp.system.prompt("Task Type: T1 | T2 | T3 | T4 | T5 | T6 | T7") %>"
model_used: "<% tp.system.prompt("Model used") %>"
duration_min: <% tp.system.prompt("Duration (minutes)") %>
status: "<% tp.system.prompt("Status: success | partial | failed") %>"
tags: [session, retro, "<% tp.date.now("YYYY-MM") %>"]
---

# Session Retro: <% tp.system.prompt("Task description") %>

> [!summary] Task Overview
> **ID:** <% tp.system.prompt("Task ID") %>
> **Complexity:** <% tp.system.prompt("Complexity") %>
> **Duration:** <% tp.system.prompt("Duration (minutes)") %> min
> **Status:** <% tp.system.prompt("Status") %>

## What Was Done

- [ ] Task 1
- [ ] Task 2
- [ ] Task 3

## Key Learnings

### What Worked Well
<!-- Patterns, approaches that were effective -->

### What Didn't Work
<!-- Failures, dead ends, anti-patterns -->

### Surprises
<!-- Unexpected behavior, discoveries -->

## Pattern Extraction

### New Pattern Discovered
<!-- Describe any new pattern that emerged -->
- **Name:** 
- **Trigger:** 
- **Action:** 
- **Confidence:** 

### Existing Pattern Applied
<!-- Link to existing patterns that helped -->
- [[pattern-name]]

## Metrics

| Metric | Target | Actual |
|--------|--------|--------|
| First Pass Success | ✅ / ❌ | |
| Rollback | ✅ / ❌ | |
| Human Review Needed | ✅ / ❌ | |
| Token Efficiency | | |

## Related Notes

- [[task-context]]
- [[design-decisions]]
- [[adr-related]]

## Next Steps

- [ ] Action item 1
- [ ] Action item 2
- [ ] Pattern to validate
