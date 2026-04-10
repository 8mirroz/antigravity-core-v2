---
type: system
role: distillation-policy
updated: 2026-04-10
---

# DISTILLATION POLICY

Defines how raw material becomes durable memory. The core anti-sludge contract.

---

## The Distillation Ladder

```
Raw output / transcript
        ↓
  00_Inbox capture (within session)
        ↓
  Distilled note (within 48h)
        ↓
  Linked, tagged, permanent note
```

Never skip steps. Never store raw output as permanent memory.

---

## What Distillation Means

A distilled note answers: **"What should the agent know next time it faces this situation?"**

It is NOT:
- A summary of what happened
- A copy of the LLM's response
- A log of tool calls

It IS:
- The insight extracted from what happened
- The decision and its rationale
- The pattern that generalizes beyond this task
- The constraint that must be respected next time

---

## Distillation Triggers

| Raw Material | Distillation Target | When |
|-------------|--------------------|----|
| Task completion (C3+) | `04_Sessions/` session note | End of session |
| Architectural choice | `03_Decisions/` decision note | When decision is made |
| Repeated solution pattern | `memory/patterns/` | After 2nd successful use |
| Research finding | `02_Knowledge/` | After validation |
| Inbox capture | Appropriate folder | Within 48h |

---

## Quality Bar for Distilled Notes

A note passes distillation if:
- [ ] It has a clear `## Summary` or `## Insight` section (≤3 sentences)
- [ ] It has frontmatter with `type`, `created`, `tags`
- [ ] It has at least one `[[wikilink]]`
- [ ] A new agent reading it would gain actionable context
- [ ] It does not duplicate an existing note

---

## What to Do With Bulk Research

When a research task produces many findings:
1. Capture raw in `00_Inbox/` immediately
2. Within 48h: extract 3–5 key insights into `02_Knowledge/`
3. If a decision resulted: create a `03_Decisions/` note
4. Delete or archive the raw inbox note

Do not keep the raw inbox note as the permanent record.
