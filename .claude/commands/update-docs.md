# /update-docs — Sync Technical Docs After Changes

Update documentation to reflect implemented behavior.

## Required Targets
- `docs/ki/` (operational learnings)
- `docs/adr/` (architectural decisions)
- `README.md` and/or local module docs when user-visible behavior changed

## Steps
1. Inspect recent changes (`git diff --name-only`).
2. Detect docs impacted by those changes.
3. Update existing docs first; create new docs only if there is no suitable place.
4. Ensure examples/commands in docs are runnable.
5. Add a short "what changed" summary with exact paths.

## Quality Bar
- No stale completion percentages.
- No contradiction between code and docs.
- No placeholder TODO docs.
