---
name: answer-from-wiki
description: Answer from the maintained wiki layer using qmd first and local fallback when qmd is unavailable.
triggers: [answer from wiki, wiki search, qmd query, knowledge retrieval]
---

# Answer From Wiki

Run `swarmctl wiki query "<question>"`. Use wiki pages as the primary context. Only inspect raw sources when the wiki answer is missing, stale, or insufficient.
