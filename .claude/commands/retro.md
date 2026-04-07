# /retro — Capture Retrospective

Capture a retrospective for the completed task into `docs/ki/`.

Steps:
1. Identify the task that was just completed
2. Determine complexity tier (C1-C5) from `configs/orchestrator/router.yaml`
3. Write retro to `docs/ki/retro_YYYY-MM-DD_<slug>.md`:

```markdown
# Retro: [Task Name]
Date: [YYYY-MM-DD]
Complexity: [C1-C5]
Duration: [estimate]

## What was done
[Summary]

## What worked well
- ...

## What was hard
- ...

## Patterns extracted
- [Pattern name]: [description] → save to docs/patterns/ if reusable

## Memory update
- [ ] Updated docs/ki/ if new system behavior
- [ ] Updated docs/adr/ if architectural decision
```

Only required for C3+. Skip for C1-C2.
