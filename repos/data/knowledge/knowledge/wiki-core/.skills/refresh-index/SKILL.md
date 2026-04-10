---
name: refresh-index
description: Refresh the qmd index for wiki-core or confirm local fallback search readiness.
triggers: [wiki reindex, refresh qmd, rebuild search]
---

# Refresh Index

Run `swarmctl wiki reindex --dry-run` before a real rebuild. If qmd is missing, report fallback mode and avoid blocking normal local search.
