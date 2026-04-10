---
created: 2026-04-08
type: pattern
name: P-VISUAL-PROMPT-PREMIUM-PRODUCT
domain: visual-generation
hit_rate: 0.0
confidence: 0.78
source: prompt-case-feed
task_types: [T5, T6]
complexity_min: C2
tags: [pattern, visual-generation, product, editorial, e-commerce]
validated: false
reuse_status: candidate_pattern
---

# Pattern: P-VISUAL-PROMPT-PREMIUM-PRODUCT - Premium Product Hero Composition

> [!abstract] Summary
> **Domain:** Visual generation
> **Min Complexity:** C2
> **Applicable Tasks:** T5 (Research), T6 (Design)
> **Validated:** Pending

## Trigger

**Signal:** User needs a polished product hero image, launch visual, or editorial packaging shot.

**Confidence Threshold:** 0.78

## Action

Compose the prompt around controlled product photography variables:

```yaml
subject: "{product or packaging}"
surface: "{stone, glass, metal, paper, reflective acrylic}"
lighting:
  - soft key light
  - subtle rim light
  - controlled specular highlights
composition:
  - centered hero or asymmetric editorial balance
  - premium negative space
  - shallow foreground/background accents
materials:
  - crisp label readability
  - realistic reflections
  - premium texture separation
negative_prompt:
  - cluttered background
  - harsh shadows
  - warped packaging
  - watermark
```

## Expected Outcome

The image should read as premium, commercially usable, and materially believable without looking over-stylized.

## Related Patterns

- [[P-VISUAL-PROMPT-STRUCTURED-JSON]] - Structured prompt IR
- [[P-VISUAL-PROMPT-TECHNICAL-BLUEPRINT]] - Product breakdown variant
- [[P-DESIGN-VAULT-BRIDGE]] - Vault retrieval loop

## Validation Checklist

- [ ] Used successfully in 3+ internal product tasks
- [ ] Product silhouette remains accurate
- [ ] Label readability survives generation
- [ ] Lighting remains controlled, not noisy

## Evolution Log

| Date | Change | By |
|------|--------|----|
| 2026-04-08 | Initial candidate from product/editorial prompt cases | agent |
