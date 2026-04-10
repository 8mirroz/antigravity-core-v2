---
created: "<% tp.date.now("YYYY-MM-DD") %>"
type: pattern
name: "<% tp.system.prompt("Pattern name (e.g., P-GLASS-CARD)") %>"
domain: "<% tp.system.prompt("Domain: design | architecture | debugging | testing | ops") %>"
hit_rate: 0.0
confidence: 0.0
source: "<% tp.system.prompt("Source: session | build-library | manual") %>"
task_types: [T3, T4]
complexity_min: C2
tags: [pattern, "<% tp.date.now("YYYY-MM") %>"]
validated: false
---

# Pattern: <% tp.system.prompt("Pattern name") %>

> [!abstract] Summary
> **Domain:** <% tp.system.prompt("Domain") %>
> **Min Complexity:** C2
> **Applicable Tasks:** T3, T4
> **Validated:** ❌

## Trigger

<!-- When should this pattern be applied? What signals indicate it's relevant? -->

**Signal:** 

**Confidence Threshold:** 0.8

## Action

<!-- What does the pattern prescribe? Step-by-step if applicable. -->

1. Step 1
2. Step 2
3. Step 3

## Expected Outcome

<!-- What should happen if the pattern is applied correctly? -->

## Evidence

### Where It Worked
<!-- Link to sessions where this pattern was successful -->
- [[session-retro-1]]
- [[session-retro-2]]

### Where It Failed
<!-- Link to sessions where this pattern didn't help -->
- 

### Metrics
| Session | Success? | Tokens Saved | Time Saved |
|---------|----------|--------------|------------|
| | ✅ / ❌ | | |

## Variations

<!-- Are there variants of this pattern for different contexts? -->

| Variant | Context | Difference |
|---------|---------|------------|
| | | |

## Related Patterns

- [[related-pattern-1]]
- [[related-pattern-2]]

## Validation Checklist

- [ ] Applied in 3+ sessions successfully
- [ ] Hit rate > 0.8
- [ ] No regressions caused
- [ ] Documented with examples
- [ ] Linked to relevant ADRs

## Evolution Log

| Date | Change | By |
|------|--------|----|
| <% tp.date.now("YYYY-MM-DD") %> | Created | agent |
