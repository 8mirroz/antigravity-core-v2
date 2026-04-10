---
created: 2026-04-08
type: prompt-case-index
source: google-sheet
description: Imported Nano Banana 2 prompt cases
tags: [prompt-cases, visual-generation, nano-banana-2]
---

# Nano Banana 2 Prompt Cases

Imported visual prompt cases from the external Google Sheet.

## Purpose

This folder stores read-only external prompt cases as Obsidian knowledge.

Rules:

- Treat case notes as provenance and inspiration, not direct runtime prompts.
- Retrieve `memory/patterns/` first.
- Promote reusable structures into validated patterns only after internal success.

## Structure

```text
knowledge/prompt-cases/nano-banana-2/
  index.md
  cases/
  taxonomies/
```

## Latest Cases

```dataview
TABLE source_row, model, prompt_type, safety_status
FROM "knowledge/prompt-cases/nano-banana-2/cases"
SORT source_row DESC
LIMIT 20
```

## Cases By Safety Status

```dataview
TABLE length(rows) AS Count
FROM "knowledge/prompt-cases/nano-banana-2/cases"
GROUP BY safety_status AS rows
SORT safety_status ASC
```

## Candidate Facets

```dataview
TABLE facets, domains
FROM "knowledge/prompt-cases/nano-banana-2/cases"
WHERE length(facets) > 0
SORT source_row DESC
LIMIT 20
```
