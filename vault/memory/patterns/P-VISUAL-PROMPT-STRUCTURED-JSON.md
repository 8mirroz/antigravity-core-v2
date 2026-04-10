---
created: 2026-04-08
type: pattern
name: P-VISUAL-PROMPT-STRUCTURED-JSON
domain: visual-generation
hit_rate: 0.0
confidence: 0.8
source: prompt-case-feed
task_types: [T5, T6]
complexity_min: C2
tags: [pattern, visual-generation, prompt-engineering, json, structured-output]
validated: false
reuse_status: candidate_pattern
---

# Pattern: P-VISUAL-PROMPT-STRUCTURED-JSON - Structured Visual Prompt IR

> [!abstract] Summary
> **Domain:** Visual generation
> **Min Complexity:** C2
> **Applicable Tasks:** T5 (Research), T6 (Design)
> **Validated:** Pending

## Trigger

**Signal:** A visual task needs repeatable prompt composition with controllable fields instead of free-form prose.

**Confidence Threshold:** 0.8

## Action

Represent the prompt as modules first, then serialize to model-specific text:

```yaml
intent: "{goal}"
subject: "{subject}"
scene: "{scene}"
composition: "{framing and layout}"
camera: "{lens, angle, distance}"
lighting: "{light model}"
materials: "{textures and surfaces}"
constraints:
  - "{hard constraints}"
negative_prompt:
  - "{artifacts to avoid}"
```

## Expected Outcome

Prompts become easier to review, reuse, diff, and promote into validated patterns.

## Related Patterns

- [[P-VISUAL-PROMPT-TECHNICAL-BLUEPRINT]] - Blueprint-specific composition
- [[P-VISUAL-PROMPT-PREMIUM-PRODUCT]] - Product hero photography
- [[P-DESIGN-VAULT-BRIDGE]] - Vault retrieval loop

## Validation Checklist

- [ ] Used in 3+ internal tasks
- [ ] Helps reduce prompt drift
- [ ] Fields remain readable and stable
- [ ] Negative prompts are explicit

## Evolution Log

| Date | Change | By |
|------|--------|----|
| 2026-04-08 | Initial candidate from Nano Banana 2 feed | agent |
