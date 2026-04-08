---
created: 2026-04-08
type: knowledge-index
tags: [knowledge, index]
---

# Knowledge Items Index

> [!book] Project Knowledge
> Synced from `docs/ki/`, `docs/adr/`, `docs/guides/` in the repository.
> Updated by `bash scripts/sync_vault.sh`.

## Architecture Decisions

```dataview
TABLE status, created, task_id
FROM "knowledge/adr"
WHERE type = "adr"
SORT created DESC
```

## Knowledge Items

```dataview
TABLE created, tags
FROM "knowledge/ki"
SORT created DESC
```

## Guides

```dataview
TABLE created, tags
FROM "knowledge/guides"
SORT created DESC
```

## Sync Status

Last synced: _Run `bash scripts/sync_vault.sh` to update_

Source: `docs/` → Destination: `vault/knowledge/`
