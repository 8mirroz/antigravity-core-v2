---
name: ui-visual-review
description: Perform automated visual regression review, accessibility (WCAG-AA) audits, token compliance checks, and layout verification for Agent OS applications.
---

# UI Visual & Accessibility Review Skill (`visual-reviewer`)

This skill governs automated quality assurance for generated or imported UI screens.

## Audit Checklist
1. **Design Token Coverage:** Verification that >=95% of color and spacing references use system tokens.
2. **Accessibility (a11y):** Compliance with WCAG-AA standards (color contrast >=4.5:1, ARIA attributes, keyboard focus states).
3. **Responsive Breakpoints:** Verification across mobile (375px), tablet (768px), and desktop (1440px).
4. **Agentic UI Guarantees:**
   - Approval actions cannot be bypassed.
   - Tool arguments are readable and sanitized.
   - Destructive actions are highlighted in amber/rose.
   - Server-authoritative run states.

## Evaluation Schema
Audit results must be formatted using `schemas/visual-review.schema.json`.
