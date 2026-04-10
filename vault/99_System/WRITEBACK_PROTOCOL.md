---
type: system
role: writeback-protocol
updated: 2026-04-10
---

# WRITEBACK PROTOCOL — Post-Session Memory Capture

Defines what the agent writes after completing work. Enforces distillation over dumping.

---

## Trigger Matrix

| Condition | Write Target | Template |
|-----------|-------------|----------|
| Any session C3+ completed | `04_Sessions/YYYY-MM-DD-<slug>.md` | [[06_Templates/session_template]] |
| Architectural decision made | `03_Decisions/YYYY-MM-DD-<slug>.md` | [[06_Templates/decision_template]] |
| New reusable pattern found | `memory/patterns/P-<NAME>.md` | [[06_Templates/knowledge_template]] |
| New knowledge distilled | `02_Knowledge/<topic>.md` | [[06_Templates/knowledge_template]] |
| Project state changed | `01_Projects/<project>.md` | Update in-place |
| Raw capture / unprocessed | `00_Inbox/<date>-<slug>.md` | [[06_Templates/inbox_capture_template]] |

---

## Write Rules

1. **Distill, don't dump.** Never paste raw output. Extract the insight.
2. **One note per concern.** Don't mix session log with decision record.
3. **Always add frontmatter.** Minimum: `type`, `created`, `project`, `tags`.
4. **Link before you leave.** Add at least one `[[wikilink]]` to related context.
5. **Update the project note.** After any significant session, update `01_Projects/<project>.md` status.
6. **Check for duplicates first.** Use `obsidian-semantic` search before creating a new note.

---

## Automation

The following scripts handle writeback automatically:

```bash
# Post-task sync (wraps any command, syncs on success)
python3 scripts/obsidian/obsidian_post_task.py \
  --project-name antigravity-core \
  --project-stage implementation \
  -- bash scripts/run_quality_checks.sh

# Manual sync of docs → vault/knowledge/
bash scripts/obsidian/sync_vault.sh
```

---

## What NOT to Write

- Raw conversation transcripts
- Duplicate content already in `docs/ki/` or `docs/adr/`
- Speculative notes with no grounding
- Notes you will never read again
- Intermediate scratch work (use `00_Inbox/` if unsure, process within 48h)
