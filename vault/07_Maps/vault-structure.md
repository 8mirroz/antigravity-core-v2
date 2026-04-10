---
type: map
created: 2026-04-10
updated: 2026-04-10
tags: [map, vault, structure]
---

# Map: Vault Structure

Full topology of `~/antigravity-vault`.

```
~/antigravity-vault/
│
├── 00_Inbox/          ← Raw captures, unprocessed. Clear within 48h.
├── 01_Projects/       ← One note per active project. Updated in-place.
├── 02_Knowledge/      ← Distilled, validated knowledge notes.
├── 03_Decisions/      ← Architectural and strategic decisions.
├── 04_Sessions/       ← Session summaries for C3+ tasks.
├── 05_People/         ← People context (collaborators, stakeholders).
├── 06_Templates/      ← Note templates. Never store content here.
├── 07_Maps/           ← Index maps and topology notes (this folder).
├── 99_System/         ← Operating contracts and agent protocols.
│   ├── AGENT_INDEX.md         ← READ FIRST
│   ├── READ_ORDER.md          ← Pre-session protocol
│   ├── WRITEBACK_PROTOCOL.md  ← Post-session protocol
│   ├── MEMORY_RULES.md        ← What belongs in memory
│   ├── MEMORY_HYGIENE.md      ← Cleanup and archival
│   ├── LINKING_POLICY.md      ← Wikilink conventions
│   └── DISTILLATION_POLICY.md ← Raw → durable knowledge
│
├── knowledge/         ← Synced from docs/ (read-only, do not edit here)
│   ├── ki/            ← Synced from docs/ki/
│   ├── adr/           ← Synced from docs/adr/
│   └── guides/        ← Synced from docs/guides/
│
└── memory/            ← Agent write-back (from template + MCP)
    ├── decisions/     ← Task-level decisions
    ├── patterns/      ← Validated reusable patterns
    ├── sessions/      ← Session retrospectives
    └── archive/       ← Pruned memory.jsonl entries
```

## Folder Purposes

| Folder | Write By | Read By | Durable? |
|--------|----------|---------|----------|
| `00_Inbox` | Agent/Human | Agent | ⏳ Ephemeral |
| `01_Projects` | Agent/Human | Agent | ✅ Long-lived |
| `02_Knowledge` | Agent/Human | Agent | ✅ Permanent |
| `03_Decisions` | Agent/Human | Agent | ✅ Permanent |
| `04_Sessions` | Agent | Agent/Human | ✅ Long-lived |
| `05_People` | Human | Agent | ✅ Long-lived |
| `06_Templates` | Human | Agent | ✅ Permanent |
| `07_Maps` | Agent/Human | Agent | ✅ Updated |
| `99_System` | Human/Architect | Agent | ✅ Permanent |
| `knowledge/` | Sync script | Agent | ✅ Read-only |
| `memory/` | Agent (MCP) | Agent | ✅ Permanent |

## Sync

`knowledge/` is populated by:
```bash
bash scripts/obsidian/sync_vault.sh
```

`memory/` is populated by the `obsidian-memory` MCP server and manually via templates.
