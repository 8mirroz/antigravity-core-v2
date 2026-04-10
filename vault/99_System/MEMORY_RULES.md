---
type: system
role: memory-contract
updated: 2026-04-10
---

# MEMORY RULES

The operating contract for the Antigravity agent memory system.

---

## What Belongs in Memory

| Category | Store In | Durable? |
|----------|----------|----------|
| Architectural decisions | `03_Decisions/` | ✅ Permanent |
| Validated patterns | `memory/patterns/` | ✅ Permanent |
| Project state snapshots | `01_Projects/` | ✅ Updated in-place |
| Session summaries (C3+) | `04_Sessions/` | ✅ Permanent |
| Distilled knowledge | `02_Knowledge/` | ✅ Permanent |
| Raw captures / unprocessed | `00_Inbox/` | ⏳ Process within 48h |
| Agent memory write-backs | `memory/decisions/`, `memory/sessions/` | ✅ Permanent |

## What Does NOT Belong in Memory

- Raw LLM output or conversation transcripts
- Temporary debug notes
- Content already canonical in `docs/ki/` or `docs/adr/` (link to it instead)
- Speculative ideas without grounding (use `00_Inbox/` with a clear expiry)
- Duplicate notes — check before creating

---

## Durability Tiers

**Permanent** — never delete without a decision note explaining why.
- `03_Decisions/`, `memory/patterns/`, `02_Knowledge/`

**Long-lived** — retain until project closes or superseded.
- `01_Projects/`, `04_Sessions/`, `memory/decisions/`, `memory/sessions/`

**Ephemeral** — process and clear within 48h.
- `00_Inbox/`

**Archive** — cold storage, not retrieved by default.
- `memory/archive/` — pruned entries from `memory.jsonl`

---

## Source of Truth Zones

| Content Type | Canonical Location | Do NOT duplicate |
|-------------|-------------------|-----------------|
| Architecture decisions | `docs/adr/` + `03_Decisions/` | Don't copy full ADR text — link |
| Knowledge items | `docs/ki/` → synced to `knowledge/ki/` | Don't re-write in `02_Knowledge/` |
| Agent session memory | `04_Sessions/` | Not in `memory.jsonl` (that's working memory) |
| Routing config | `configs/orchestrator/router.yaml` | Not in vault |
| Role contracts | `configs/orchestrator/role_contracts/` | Not in vault |

---

## Memory Pollution Prevention

- Never store content that has no retrieval value
- Never create a note you won't read again
- If unsure: use `00_Inbox/`, set a review date in frontmatter
- Run `MEMORY_HYGIENE.md` protocol monthly
