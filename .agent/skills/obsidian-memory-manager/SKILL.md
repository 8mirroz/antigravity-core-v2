---
name: obsidian-memory-manager
description: Zera's Obsidian vault memory management — read, write, search, and sync with durable memory
category: zera
tags: [memory, obsidian, vault, write-back, durable-memory]
trigger: Always active when obsidian-disk or obsidian-memory MCP is available
version: 1.0
created: 2026-04-14
---

# Obsidian Memory Manager
---
name: obsidian-memory-manager
description: Zera's dual Obsidian vault memory management — antigravity-vault for project knowledge, zera-vault for personal development/AGI journey
category: zera
tags: [memory, obsidian, dual-vault, write-back, durable-memory]
trigger: Always active when obsidian MCP servers are available
version: 1.1
created: 2026-04-14
---

# Obsidian Memory Manager — Dual Vault Architecture

Zera uses **two vaults** with distinct purposes:

| Vault | Path | Purpose | Write Trigger |
|-------|------|---------|---------------|
| **Antigravity** | `$VAULT_PATH` (~/.antigravity-vault) | Project knowledge, decisions, patterns | C3+ tasks, T4/T5 decisions |
| **Zera Personal** | `$ZERA_VAULT_PATH` (~/zera/vault) | Personal development, reflection, AGI journey, growth | Any reflection, evolution cycle |

## Vaults Structure

### Antigravity Vault (Project Knowledge)
```
~/.antigravity-vault/
├── memory/
│   ├── zera/           ← Zera's project context
│   ├── decisions/      ← ADR-style decisions
│   ├── patterns/       ← reusable patterns
│   └── sessions/       ← task sessions
├── knowledge/
│   ├── ki/             ← 66+ knowledge items
│   ├── adr/            ← architecture decisions
│   └── guides/         ← guides
├── loops/              ← 10 evolution cycles
└── research/           ← research notes
```

### Zera Personal Vault (AGI Journey)
```
~/zera/vault/
├── 04-memory/          ← durable context, lessons, patterns
├── loops/              ← evolution loops
│   ├── karpathy/
│   ├── rsi/
│   └── ... (10 loops)
├── 06-agents/          ← agent profiles
│   ├── artem-profile.md
│   └── zera-persona.md
└── reports/            ← evolution reports
```

## MCP Servers

| Server | Vault | Use For |
|--------|-------|---------|
| `antigravity-disk` | Antigravity | Read project knowledge |
| `antigravity-semantic` | Antigravity | Semantic search |
| `antigravity-memory` | Antigravity | Write project memories |
| `zera-disk` | Zera Personal | Read personal context |
| `zera-memory` | Zera Personal | Write personal reflections |

## Decision Tree: Which Vault?

```
Task comes in
    │
    ├── Is it about Antigravity Core project?
    │       └── YES → antigravity-vault
    │
    ├── Is it personal reflection / AGI growth / self-evolution?
    │       └── YES → zera-vault
    │
    └── Default: antigravity-vault (project)
```

## Read Operations

### Before C3+ Task (Project Context)
```
1. Use antigravity_disk_search_notes to find related notes
2. Use antigravity_disk_read_notes to read relevant files
3. Inject into working memory
```

### Before Personal Reflection (Zera Growth)
```
1. Use zera_disk_search_notes to find related notes
2. Read zera-persona.md, lessons.md, evolution-memory.md
3. Inject into context for reflection
```

## Write Operations

### Antigravity Vault (Project)
| Event | Target | Format |
|-------|--------|--------|
| Task completed (C3+) | `memory/sessions/` | Markdown + frontmatter |
| Pattern detected | `memory/patterns/` | Markdown + frontmatter |
| Decision made (T4/T5) | `memory/decisions/` | Markdown + frontmatter |

### Zera Personal Vault (Growth)
| Event | Target | Format |
|-------|--------|--------|
| Self-evolution cycle | `04-memory/lessons.md` | Append entry |
| AGI milestone | `04-memory/evolution-memory.md` | Append entry |
| Personal insight | `04-memory/durable-context.md` | Markdown |
| Pattern in growth | `04-memory/patterns.md` | Append entry |

## Auto-Sync Rules

### Project Memory → Antigravity Vault
```
C3+ task completed    → antigravity/memory/sessions/
Pattern detected      → antigravity/memory/patterns/
Decision made         → antigravity/memory/decisions/
```

### Zera Growth → Zera Personal Vault
```
Evolution cycle done  → zera/loops/evolve-history.md
New insight          → zera/04-memory/durable-context.md
Lesson learned        → zera/04-memory/lessons.md
Pattern detected     → zera/04-memory/patterns.md
```

## Quality Gates

### Antigravity Writes
- Minimum 100 chars meaningful content
- At least 1 [[wikilink]] or tag
- Valid frontmatter required

### Zera Personal Writes
- Minimum 50 chars reflection
- Can be more personal/narrative
- Focus on growth, not just facts

## Example Workflow

### Project Task (Write to Antigravity)
```
1. Task: implement memory integration (C4)
2. Complete successfully
3. Write to: antigravity/memory/sessions/2026-04-14-C4-memory-integration.md
4. Include: frontmatter + insights + [[wikilinks]]
```

### Personal Reflection (Write to Zera)
```
1. Trigger: after self-evolution cycle
2. Reflect on: what learned about AGI journey
3. Write to: zera/04-memory/lessons.md
4. Include: personal insights, growth observations
```

---

*Dual vault architecture — part of Zera's memory system*
*See also: `configs/tooling/memory_write_policy.yaml`*