---
name: orchestrate-ui-supply-chain
description: Orchestrate governed UI research, component intake, review, and human approval for Agent OS UI Supply Chain work.
---

# Orchestrate UI Supply Chain

Use for C3+ UI supply-chain work. Read `07_UI_SUPPLY_CHAIN.md`, select at most three independent lanes, and preserve the parent policy boundary.

1. Research only through `research-ui-references`; produce evidence, never code execution.
2. Scout candidates and license evidence with `scout-ui-components`.
3. Permit `import-ui-component` only after a human import gate; use an isolated worktree.
4. Require `review-ui-component` and named human approval before `APPROVED`.

Stop at `BLOCKED` for missing license, immutable commit, capture, validation, or policy denial. Never schedule promotion, memory write, PR, deployment, or fallback browser.
