---
created: 2026-04-08
type: vault-index
description: Antigravity Core knowledge vault
---

# Antigravity Vault Index

> [!overview] Vault Structure
> ```
> knowledge/     ← Project knowledge (synced from docs/)
> memory/        ← Agent memory (write-back from tasks)
> projects/      ← Project-specific context
> .obsidian/     ← Plugin configs & templates
> ```

## Quick Links

### Knowledge
- [[knowledge/design/]] — Design systems & decisions
- [[knowledge/ki/]] — Knowledge items
- [[knowledge/adr/]] — Architecture decisions
- [[knowledge/guides/]] — How-to guides
- [[knowledge/prompt-cases/nano-banana-2/index]] — External visual prompt cases

### Memory
- [[memory/decisions/]] — Task decisions (T4/T5)
- [[memory/patterns/]] — Validated patterns
- [[memory/sessions/]] — Session retrospectives (C3+)
- [[memory/archive/]] — Pruned memory (cold storage)

### Projects
- [[projects/antigravity-core/status]] — Current state
- [[projects/antigravity-core/roadmap]] — Planned work

## Prompt Case Import

Import external visual prompt cases into the vault:

```bash
python3 scripts/import_visual_prompt_cases.py \
  --vault "$VAULT_PATH" \
  --limit 30
```

This writes read-only case notes into `knowledge/prompt-cases/nano-banana-2/` and keeps raw external prompts out of runtime retrieval by default.

---

## Recent Activity

```dataview
TABLE created, type, status
FROM "memory/sessions"
SORT created DESC
LIMIT 10
```

## Validated Patterns

```dataview
TABLE hit_rate, confidence, domain
FROM "memory/patterns"
WHERE validated = true
SORT hit_rate DESC
```

## Open Decisions

```dataview
TABLE created, task_id, complexity
FROM "memory/decisions"
WHERE status = "proposed"
SORT created DESC
```

---

## Vault Stats

```dataviewjs
const files = app.vault.getMarkdownFiles();
const byType = {};
for (const file of files) {
  const cache = app.metadataCache.getFileCache(file);
  const type = cache?.frontmatter?.type || "other";
  byType[type] = (byType[type] || 0) + 1;
}
dv.table(["Type", "Count"], Object.entries(byType).sort((a,b) => b[1] - a[1]));
```
