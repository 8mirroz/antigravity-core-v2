---
created: 2026-04-08
type: pattern
name: P-VISUAL-PROMPT-TECHNICAL-BLUEPRINT
domain: visual-generation
hit_rate: 0.0
confidence: 0.75
source: prompt-case-feed
task_types: [T5, T6]
complexity_min: C2
tags: [pattern, visual-generation, prompt-engineering, blueprint, infographic]
validated: false
reuse_status: candidate_pattern
---

# Pattern: P-VISUAL-PROMPT-TECHNICAL-BLUEPRINT - Orthographic Product Blueprint

> [!abstract] Summary
> **Domain:** Visual generation
> **Min Complexity:** C2
> **Applicable Tasks:** T5 (Research), T6 (Design)
> **Validated:** Pending
> **Source:** Nano Banana 2 prompt-case feed

## Trigger

**Signal:** User needs a clean product/technical explainer image with multiple views, labels, measurements, or schematic styling.

**Confidence Threshold:** 0.75

Use this pattern for product breakdowns, concept boards, engineering-style visuals, and documentation hero images where visual clarity matters more than photorealistic atmosphere.

## Action

Compose a new prompt from this structure instead of copying an external prompt:

```yaml
subject: "{user-owned product or generic concept}"
view_system:
  - orthographic front view
  - side view
  - top view
line_style: "white vector line art, thin construction lines"
annotation_system:
  - precise measurement arrows
  - readable labels
  - schematic callouts
background: "deep blue grid background"
composition: "minimal engineering blueprint layout"
quality: "high detail, clean spacing, no clutter"
negative_prompt:
  - messy labels
  - illegible text
  - overlapping annotations
  - watermark
```

## Expected Outcome

The result should look like a premium technical blueprint: clear product silhouette, readable annotation hierarchy, and consistent orthographic views.

## Evidence

### Where It Worked

- [[Nano Banana 2 Prompt Cases]] - External case row for technical blueprint composition

### Where It Failed

- None yet; pattern is pending internal validation.

### Metrics

| Session | Success? | Tokens Saved | Time Saved |
|---------|----------|--------------|------------|
| prompt-case-feed-import | pending | TBD | TBD |

## Variations

| Variant | Context | Difference |
|---------|---------|------------|
| Product blueprint | E-commerce/product spec | Add material callouts and dimensions |
| UI feature blueprint | Product docs | Replace physical views with interface panels |
| Concept schematic | Research/explainer | Use generic component labels and flow arrows |

## Related Patterns

- [[P-VISUAL-PROMPT-STRUCTURED-JSON]] - Structured prompt IR for visual tasks
- [[P-VISUAL-PROMPT-PREMIUM-PRODUCT]] - Product hero photography pattern
- [[P-DESIGN-VAULT-BRIDGE]] - Vault pattern retrieval loop

## Validation Checklist

- [ ] Applied in 3+ internal sessions successfully
- [ ] Labels are readable in generated outputs
- [ ] No external raw prompt copied into runtime
- [ ] No brand/likeness dependency
- [ ] Documented with example before promotion

## Evolution Log

| Date | Change | By |
|------|--------|----|
| 2026-04-08 | Initial candidate pattern from Nano Banana 2 prompt feed | agent |
