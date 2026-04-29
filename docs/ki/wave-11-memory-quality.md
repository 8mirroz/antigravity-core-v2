# Wave 11 — BM25 Memory Quality

**Date:** 2026-04-12
**Status:** Implemented
**Scope:** `.agent/memory/memory.jsonl` — 2,711 entries

## Summary

Wave 11 создала автоматическую проверку качества BM25 memory store.

## Checks

| Check | Description |
|-------|-------------|
| JSON validity | Every line is valid JSON |
| Duplicate IDs | No duplicate `id` values |
| Empty lines | No blank lines in file |
| Missing fields | Checks for expected fields (id, text, timestamp, source, tags) |
| Field distribution | Reports top 10 fields by frequency |
| File size | Tracks total bytes |

## Results

| Metric | Value |
|--------|-------|
| Total entries | 2,711 |
| Unique IDs | 2,711 ✅ |
| Duplicate IDs | 0 ✅ |
| Invalid JSON | 0 ✅ |
| Empty lines | 0 ✅ |
| File size | 7,412,142 bytes (7.1 MB) |

### Top Fields

| Field | Count | Coverage |
|-------|-------|----------|
| id | 2,711 | 100% |
| key | 2,711 | 100% |
| payload | 2,711 | 100% |
| digest | 2,526 | 93% |
| created_at | 2,526 | 93% |
| expires_at | 2,526 | 93% |
| memory_class | 2,526 | 93% |
| confidence | 2,526 | 93% |
| correlation_id | 2,526 | 93% |
| source_confidence | 2,483 | 92% |

### Missing Expected Fields

- `timestamp` — not used (uses `created_at` instead)
- `text` — not used (uses `payload` instead)
- `source` — not used (uses `source_confidence` instead)
- `tags` — not implemented yet

These are informational only, not errors — the memory system uses a different schema.

## Commands

```bash
# Check memory only
python3 scripts/workflow_and_memory_checker.py --only memory

# Full check
python3 scripts/workflow_and_memory_checker.py

# JSON output
python3 scripts/workflow_and_memory_checker.py --json
```
