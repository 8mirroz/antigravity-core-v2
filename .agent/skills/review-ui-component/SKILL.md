---
name: review-ui-component
description: Review UI component provenance, security, accessibility, tokens, and validation evidence before a human approval decision.
---

# Review UI Component

Run the canonical validator plus typecheck, unit, visual, a11y, reduced-motion and network-call checks. Validate full hashes, license notice, dependency policy and token coverage >=95%.

Output `PASSED`, `WARNINGS`, or `REJECTED` evidence. A reviewer may deny promotion but may not approve it or mutate locks/status.
