---
created: 2026-04-08
type: knowledge-sync
description: Sync configuration for docs → vault
tags: [config, sync]
---

# Knowledge Sync Configuration

## Sync Rules

| Source | Destination | Mode | Delete |
|--------|-------------|------|--------|
| `docs/ki/` | `vault/knowledge/ki/` | rsync | ✅ |
| `docs/adr/` | `vault/knowledge/adr/` | rsync | ✅ |
| `docs/guides/` | `vault/knowledge/guides/` | rsync | ✅ |
| `.agent/memory/build-library/` | `vault/memory/patterns/` | rsync | ❌ |

## Exclusions

Files/folders excluded from sync:
- `*.json` (non-Markdown data)
- `.git/` (git metadata)
- `__pycache__/` (Python cache)
- `*.pyc` (compiled Python)

## Schedule

| Trigger | Action |
|---------|--------|
| Manual run | Full sync |
| `--watch` mode | Sync on file change (fswatch) |
| CI/CD pipeline | Sync on docs/ change |
| Agent task complete | Sync affected files only |

## Verification

After sync, verify:
1. File count matches (source ≤ destination)
2. Frontmatter intact (no `---` corruption)
3. Wikilinks preserved (no `[[` → `[` conversion)

```bash
# Verify sync
diff -rq docs/ki/ "$VAULT_PATH/knowledge/ki/" --exclude="*.json" --exclude=".git"
```

## MCP Bridge

After sync, notify MCP servers:
```bash
# Trigger re-index (if Smart Connections running)
curl -X POST http://localhost:3000/reindex \
  -H "Content-Type: application/json" \
  -d '{"vault_path": "$VAULT_PATH"}'
```
