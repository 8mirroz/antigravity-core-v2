---
name: brainstorming
description: "You MUST use this before any creative work - creating features, building components, adding functionality, or modifying behavior. Explores user intent, requirements and design before implementation."
---

# Brainstorming Ideas Into Designs

## Process

1. **Understand**: Check project state (files, docs, commits). Ask one question at a time (prefer multiple choice). Focus on purpose, constraints, success criteria.
2. **Explore approaches**: Propose 2-3 options with trade-offs. Lead with recommendation + reasoning.
3. **Present design**: Break into 200-300 word sections. Validate each section before continuing. Cover: architecture, components, data flow, error handling, testing.

## After Design

- Write to `docs/plans/YYYY-MM-DD-<topic>-design.md` (use elements-of-style if available)
- Commit design doc
- If continuing: ask "Ready for implementation?" → use git worktrees + writing-plans

## Principles

- **One question at a time** — never overwhelm
- **Multiple choice preferred** — easier to answer
- **YAGNI ruthlessly** — cut unnecessary features
- **Explore alternatives** — always 2-3 approaches first
- **Incremental validation** — present + validate in sections
