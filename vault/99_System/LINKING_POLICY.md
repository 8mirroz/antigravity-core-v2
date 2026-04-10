---
type: system
role: linking-policy
updated: 2026-04-10
---

# LINKING POLICY

Defines how notes in this vault link to each other and to external sources.

---

## Wikilink Rules

**Always use `[[wikilinks]]`** for internal vault references — never bare filenames or relative paths.

| Link Type | Format | Example |
|-----------|--------|---------|
| Note in same folder | `[[note-name]]` | `[[session_template]]` |
| Note in another folder | `[[folder/note-name]]` | `[[03_Decisions/2026-04-10_obsidian]]` |
| Note with display text | `[[path\|Display Text]]` | `[[knowledge/adr/ADR-001\|Routing ADR]]` |
| External URL | Markdown link | `[Docs](https://...)` |

---

## Required Links Per Note Type

**Project notes** must link to:
- Related decisions in `03_Decisions/`
- Related knowledge in `02_Knowledge/` or `knowledge/ki/`
- Last session note in `04_Sessions/`

**Decision notes** must link to:
- The project it affects: `[[01_Projects/<project>]]`
- Any ADR it implements or supersedes: `[[knowledge/adr/ADR-XXX]]`
- Follow-up session if applicable

**Session notes** must link to:
- The project: `[[01_Projects/<project>]]`
- Any decisions made: `[[03_Decisions/...]]`
- Any patterns extracted: `[[memory/patterns/P-...]]`

**Knowledge notes** must link to:
- Related decisions or ADRs
- Projects where this knowledge applies

---

## Linking to External Sources (docs/)

The `knowledge/` folder is synced from `docs/`. Link to it as:
```
[[knowledge/ki/AGENT_OS_V2_RU]]
[[knowledge/adr/ADR-002_bm25_over_hnsw]]
```

Do not copy content from `docs/` into vault notes — link to it.

---

## Graph Health Target

After 30 days of active use:
- Every note in `01_Projects/`, `03_Decisions/`, `04_Sessions/` should have ≥2 outbound links
- No orphan notes in `02_Knowledge/` or `memory/patterns/`
