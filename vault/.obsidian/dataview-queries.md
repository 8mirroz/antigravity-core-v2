# Dataview Queries — Antigravity Vault

A library of reusable Dataview queries for the Antigravity vault.

## Design System Queries

### Latest Design System
````markdown
```dataview
TABLE version, style, project, created
FROM "knowledge/design"
WHERE type = "design-system"
SORT created DESC
LIMIT 1
```
````

### All Design Systems by Style
````markdown
```dataview
TABLE style, project, created
FROM "knowledge/design"
WHERE type = "design-system"
GROUP BY style
SORT length(rows) DESC
```
````

### Design Decisions
````markdown
```dataview
TABLE created, complexity, tags
FROM "knowledge/design/decisions"
WHERE type = "adr"
SORT created DESC
```
````

## Memory Queries

### Session Statistics
````markdown
```dataview
TABLE 
  length(rows) AS Sessions,
  round(avg(rows.duration_min), 1) AS "Avg Duration (min)",
  round(sum(length(filter(rows.status, (s) => s = "success"))) / length(rows) * 100, 1) + "%" AS "Success Rate"
FROM "memory/sessions"
GROUP BY dateformat(created, "yyyy-MM") AS month
SORT month DESC
```
````

### Pattern Effectiveness
````markdown
```dataview
TABLE 
  name, 
  hit_rate, 
  confidence, 
  validated,
  length(file.outlinks) AS "Linked To"
FROM "memory/patterns"
SORT hit_rate DESC
```
````

### Patterns by Domain
````markdown
```dataview
TABLE 
  length(rows) AS Count,
  avg(rows.hit_rate) AS "Avg Hit Rate",
  sum(filter(rows, (r) => r.validated).length) AS Validated
FROM "memory/patterns"
GROUP BY domain
SORT length(rows) DESC
```
````

### Tasks by Complexity
````markdown
```dataview
TABLE 
  length(rows) AS Tasks,
  sum(filter(rows.status, (s) => s = "success")) AS Success,
  sum(filter(rows.status, (s) => s != "success")) AS Failed
FROM "memory/sessions"
GROUP BY complexity
SORT file.name ASC
```
````

## Decision Tracking

### Open Decisions
````markdown
```dataview
TABLE created, task_id, complexity
FROM "memory/decisions"
WHERE status = "proposed"
SORT created DESC
```
````

### Decision Velocity
````markdown
```dataview
TABLE 
  length(rows) AS Decisions
FROM "memory/decisions"
GROUP BY dateformat(created, "yyyy-MM") AS month
SORT month DESC
```
````

## Vault Health

### File Counts by Type
````markdown
```dataview
TABLE length(rows) AS Count
FROM ""
GROUP BY type
SORT length(rows) DESC
```
````

### Files Without Tags
````markdown
```dataview
TABLE file.folder, created
FROM ""
WHERE !tags
SORT file.ctime DESC
```
````

### Recently Modified
````markdown
```dataview
TABLE type, tags, created
FROM ""
SORT file.mtime DESC
LIMIT 20
```
````

### Orphaned Notes (no incoming links)
````markdown
```dataview
TABLE file.folder, created
FROM ""
WHERE length(file.inlinks) = 0
  AND file.folder != ".obsidian"
  AND type != "vault-index"
SORT file.ctime DESC
```
````

## Knowledge Gap Analysis

### Task Types Without Sessions
````markdown
```dataview
TABLE 
  length(rows) AS Sessions
FROM "memory/sessions"
GROUP BY task_type
SORT file.name ASC
```
````

### Patterns Without Validation
````markdown
```dataview
TABLE name, domain, confidence, created
FROM "memory/patterns"
WHERE validated = false
ORDER BY created DESC
```
````

### Design Systems by Month
````markdown
```dataview
TABLE 
  length(rows) AS Systems,
  map(rows, (r) => r.style) AS Styles
FROM "knowledge/design"
WHERE type = "design-system"
GROUP BY dateformat(created, "yyyy-MM") AS month
SORT month DESC
```
````

## Cross-Reference

### Sessions Using Specific Patterns
````markdown
```dataview
TABLE task_id, complexity, status, duration_min
FROM "memory/sessions"
WHERE contains(patterns, [[P-GLASS-CARD]])
SORT created DESC
```
````

### Decisions Affecting Patterns
````markdown
```dataview
TABLE task_id, task_type, created
FROM "memory/decisions"
WHERE contains(file.outlinks, [[memory/patterns/]])
SORT created DESC
```
````
