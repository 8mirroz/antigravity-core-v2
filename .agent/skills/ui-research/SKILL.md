---
name: ui-research
description: Perform read-only research on UI design systems (Refero Styles), extract design tokens, and generate locked DESIGN.md specs for Agent OS App Studio.
---

# UI Research Skill (`ui-researcher`)

This skill governs how agents analyze design reference systems, extract design tokens, and create immutable `DESIGN.md` files for Agent OS applications.

## Agent Persona: `ui-researcher`
- **Execution Mode:** Strictly **READ-ONLY**.
- **Input:** `APP_SPEC.yaml` or user design reference requirements.
- **Allowed Actions:**
  1. Inspect design reference snapshots (e.g. Refero Styles).
  2. Synthesize color palettes, typography, spacing grids, and component rules.
  3. Emit locked `design/profiles/<profile_id>/DESIGN.md` and `tokens.json`.
  4. Write `design/sources.lock.yaml` with snapshot provenance.
- **Forbidden Actions:**
  - Writing application code.
  - Making live remote network requests to untrusted APIs.
  - Mutating runtime UI code directly.

## Workflow Pipeline
```text
APP_SPEC
  ↓
ui-researcher (Inspects Refero design references)
  ↓
Collect max 3 design directions
  ↓
Generate DESIGN.md + tokens.json
  ↓
User/Architect approval
  ↓
Lock design profile (content_hash)
```
