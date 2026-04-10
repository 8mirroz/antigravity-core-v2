---
type: system
role: hygiene-protocol
updated: 2026-04-10
---

# MEMORY HYGIENE

Run this protocol monthly or after any major project phase completes.

---

## Inbox Processing (weekly)

1. Open `00_Inbox/`
2. For each note older than 48h:
   - If valuable → distill and move to `02_Knowledge/`, `03_Decisions/`, or `04_Sessions/`
   - If redundant → delete
   - If unclear → add `review_by` frontmatter and leave for one more cycle
3. Inbox should be empty or near-empty after processing

---

## Deduplication (monthly)

1. Search for notes with similar titles across `02_Knowledge/` and `memory/patterns/`
2. If two notes cover the same topic: merge into the more complete one, delete the other
3. Check `03_Decisions/` against `knowledge/adr/` — decisions should link to ADRs, not duplicate them

---

## Stale Note Review (monthly)

Flag notes where `updated` frontmatter is older than 90 days and the project is still active:
- Project notes in `01_Projects/` — update status or archive
- Knowledge notes in `02_Knowledge/` — verify still accurate
- Pattern notes in `memory/patterns/` — verify still validated

---

## Archival Rules

Move to `memory/archive/` when:
- A project is closed (move its `01_Projects/` note)
- A decision is superseded (keep original, add `superseded_by` frontmatter)
- A pattern is invalidated (add `status: deprecated`)

Never delete permanent notes — archive instead.

---

## Anti-Sludge Checks

- No note should be a raw paste of LLM output
- No note should have an empty `## Summary` or `## Insight` section
- No note should exist without at least one `[[wikilink]]`
- No note should have `type: inbox` older than 7 days

---

## Automation

```bash
# Check vault health
python3 templates/obsidian-vault/scripts/obsidian_health.py

# Re-sync knowledge from docs/
bash scripts/obsidian/sync_vault.sh
```
