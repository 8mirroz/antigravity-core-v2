---
type: system
role: read-protocol
updated: 2026-04-10
---

# READ ORDER — Pre-Session Context Loading

Execute this read sequence before starting any non-trivial task (C2+).

---

## Mandatory (every session)

1. **[[99_System/AGENT_INDEX]]** — active projects, recent decisions, high-value knowledge
2. **[[01_Projects/<active-project>]]** — current state, blockers, last known status
3. **[[03_Decisions/]]** — scan titles of last 3 decisions for relevant context

## For C3+ tasks

4. **[[04_Sessions/]]** — read the last 1–2 session notes for the relevant project
5. **[[memory/patterns/]]** — check if a validated pattern exists for the task type
6. **[[knowledge/adr/]]** — check if an ADR constrains the approach

## For T4/T5 tasks (Architect / Research)

7. **[[knowledge/ki/]]** — scan for relevant knowledge items
8. **[[07_Maps/memory-flow]]** — understand current memory architecture before modifying it
9. Run semantic search via `obsidian-semantic` MCP: query the task intent before writing new notes

---

## What NOT to Read

- Do not read all of `knowledge/ki/` linearly — use semantic search or the index
- Do not read `memory/archive/` unless explicitly investigating historical context
- Do not read `00_Inbox/` before starting work — process it after, not before

---

## Fast Path (C1/C2 tasks)

Read only `AGENT_INDEX.md` + the relevant project note. Skip the rest.
