---
description: Post-task retrospective capture to docs/ki and optional pattern extraction
---

# Self-Learning Retro Workflow (Agent OS v3 bootstrap-safe)

**Goal:** формализовать пост-задачный capture для накопления повторно используемого опыта.

## Trigger
- Successful `quality` or `swarm` task (`C3+`)
- Repeated failure with a verified root cause and fix

## Steps
1. Collect facts:
   - task type / complexity / model tier / workflow
   - symptom / root cause / fix / verification
2. Fill `docs/patterns/KI_CAPTURE_TEMPLATE.md` structure.
3. Save retrospective in `docs/ki/` (manual or scripted, with approval when required).
4. If reusable, extract a separate pattern into `docs/patterns/`.
5. Emit `retro_written` trace event into `AGENT_OS_TRACE_FILE` (if enabled).

## Output quality bar
- Facts only (no speculation unless explicitly marked)
- Includes verification command/result
- Mentions routing/policy implications if any

## Guardrails
- No secrets in captures
- No direct rules changes; produce `diff-spec` only

