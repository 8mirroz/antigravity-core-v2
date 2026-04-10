---
created: 2026-04-08
type: memory-index
tags: [memory, index]
---

# Memory Index

> [!memory] Agent Memory
> Long-term durable memory written by the agent after C3+ tasks.
> Structure: decisions / patterns / sessions / archive

## Memory Layers

| Layer | Location | TTL | Purpose |
|-------|----------|-----|---------|
| HOT | `.agent/memory/working_memory.json` | 24h | Session context |
| WARM | `.agent/skills/`, `build-library/` | Indefinite | BM25 indexed |
| COLD | `vault/memory/` | Indefinite | Semantic + graph |

## Decisions

```dataview
TABLE task_id, task_type, complexity, created
FROM "memory/decisions"
SORT created DESC
LIMIT 10
```

## Patterns (Validated)

```dataview
TABLE name, domain, hit_rate, confidence, source
FROM "memory/patterns"
WHERE validated = true
SORT hit_rate DESC
```

## Patterns (Pending Validation)

```dataview
TABLE name, domain, confidence, source, created
FROM "memory/patterns"
WHERE validated = false
SORT created DESC
```

## Recent Sessions

```dataview
TABLE task_id, complexity, task_type, status, duration_min, model_used
FROM "memory/sessions"
SORT created DESC
LIMIT 15
```

## Pattern Effectiveness

```dataview
TABLE rows.file.link AS Pattern, length(rows) AS Uses, avg(rows.hit_rate) AS "Avg Hit Rate"
FROM "memory/sessions"
FLATTEN patterns
GROUP BY patterns AS rows
SORT length(rows) DESC
```

## Memory Growth

```dataview
TABLE length(rows) AS Count
FROM "memory"
GROUP BY dateformat(created, "yyyy-MM") AS month
SORT month DESC
```
