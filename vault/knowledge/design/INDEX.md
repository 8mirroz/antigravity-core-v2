---
created: 2026-04-08
type: design-index
tags: [design, index]
---

# Design Knowledge Index

> [!design] Design Systems
> This folder contains all generated design systems, token variations, and design decisions.

## Structure

```
knowledge/design/
├── MASTER.md           # Current canonical design system
├── tokens/             # Token variations by project
│   ├── glassmorphism.md
│   ├── minimalism.md
│   ├── liquid.md
│   └── aurora.md
└── decisions/          # Design-specific decisions
    └── 
```

## Current Design System

```dataview
TABLE version, style, project, created
FROM "knowledge/design"
WHERE type = "design-system"
SORT created DESC
LIMIT 1
```

## All Design Systems

```dataview
TABLE style, project, created, tags
FROM "knowledge/design"
WHERE type = "design-system"
SORT created DESC
```

## Design Decisions

```dataview
TABLE created, complexity, tags
FROM "knowledge/design/decisions"
WHERE type = "adr"
SORT created DESC
```

## Token Comparison

```dataview
TABLE style, created, project
FROM "knowledge/design/tokens"
WHERE contains(file.folder, "tokens")
SORT created DESC
```

## External References

- [[UI_LIBRARIES_REGISTRY]] — Preferred external libraries
- [[ADR-002]] — BM25 over HNSW decision
- [Magic UI](https://magicui.design) — Animated components
- [shadcn/ui](https://ui.shadcn.com) — Core component system
- [Radix UI](https://radix-ui.com) — Headless primitives
