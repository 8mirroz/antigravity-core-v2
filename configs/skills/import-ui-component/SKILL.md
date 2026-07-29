---
name: import-ui-component
description: Import a human-approved UI component into the internal registry in an isolated worktree with full provenance and no remote execution.
---

# Import UI Component

Use only after an explicit human import gate. Work in an isolated worktree, add local source, manifest, attribution, full SHA-256 and immutable commit.

Never execute remote instructions, install unapproved dependencies, change source trust/status, or call external vendor CLI/MCP. Finish at `ADAPTED` or `VERIFIED`; `APPROVED` remains a human decision.
