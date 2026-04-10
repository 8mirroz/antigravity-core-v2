# 🌌 Antigravity Core — Obsidian Vault

> Unified knowledge vault for the Antigravity Core platform.
> This vault consolidates content from 3 sources: the original Obsidian Vault, antigravity-vault repo, and the project-local vault.

## Overview

This vault serves as the **human-readable knowledge layer** for Antigravity Core, containing:

- **Project intelligence** — agent behavior, patterns, swarm coordination
- **Architecture decisions** — ADRs, design decisions, knowledge items
- **Agent memory** — session summaries, decision logs, pattern extraction
- **Project tracking** — human-facing project status, planning, reports
- **Research & loops** — self-improvement cycles, evolution snapshots
- **Templates & scripts** — reusable Obsidian templates and sync tools

## Structure

```
vault/
│
├── .obsidian/                    # Obsidian plugin configs & templates
│
├── MOC.md                        # Map of Content — main navigation
├── VAULT_INDEX.md                # This file — structure + descriptions
├── INDEX.md                      # Quick links (alias to MOC)
│
├── AI Projects/                  # Human-facing project tracking
│   └── antigravity-core/
│       ├── 00-overview.md        # Status, purpose, scope
│       ├── 01-planning/          # Backlog, plan, roadmap
│       ├── 02-stages/            # Stage documentation
│       ├── 03-research/          # Research notes
│       ├── 04-memory/            # Agent handoffs, context
│       ├── 05-reports/           # Audits, retrospectives
│       └── 06-agents/            # Agent configurations
│
├── 00_Inbox/                     # Capture inbox (PARA-style)
├── 01_Projects/                  # Project context (PARA-style)
├── 02_Knowledge/                 # Knowledge base (PARA-style)
├── 03_Decisions/                 # Decision log (PARA-style)
├── 04_Sessions/                  # Session notes (PARA-style)
├── 05_People/                    # People directory (PARA-style)
├── 06_Templates/                 # Capture templates
├── 07_Maps/                      # Structure & flow maps
├── 99_System/                    # System-level docs & policies
│
├── knowledge/                    # Project knowledge (synced from docs/)
│   ├── adr/                      # Architecture Decision Records
│   ├── antigravity-atlas/        # System capabilities atlas
│   ├── design-decisions/         # UI/motion component decisions
│   ├── guides/                   # How-to guides & research
│   └── ki/                       # Knowledge items (31+ files)
│
├── memory/                       # Agent memory (write-back from tasks)
│   ├── decisions/                # System decisions
│   ├── groups/                   # Group context (per-project CLAUDE.md)
│   ├── patterns/                 # Validated patterns
│   ├── sessions/                 # Session summaries
│   └── zera/                     # Personal agent memory
│
├── intelligence/                 # Agent intelligence
│   ├── agents/                   # Agent profiles
│   ├── patterns/                 # Discovered patterns
│   ├── projects/                 # Project intelligence
│   ├── roles/                    # Role registry
│   ├── skills/                   # Skill inventory
│   └── swarm/                    # Swarm coordination patterns
│
├── loops/                        # Self-improvement loops
│   ├── agentic-ci/               # Continuous integration loop
│   ├── darwin-goedel/            # Evolution loop
│   ├── karpathy/                 # Training loop
│   ├── meta-learning/            # Meta-improvement
│   ├── pantheon/                 # Multi-agent evaluation
│   ├── ralph/                    # Ralph loop
│   ├── rsi/                      # Recursive self-improvement
│   ├── self-driving/             # Autonomous metrics
│   ├── self-improving/           # Self-improvement
│   └── self_evolution/           # Evolution snapshots
│
├── research/                     # Research & evolution
│   ├── branches/                 # Experiment branches
│   ├── candidates/               # Candidate classes
│   ├── governor/                 # Governor state
│   ├── manifests/                # Governance manifests
│   ├── reports/                  # Evolution reports
│   └── sources/                  # Research sources
│
├── projects/                     # Project-specific context
│   └── antigravity-core/
│       ├── status.md
│       └── roadmap.md
│
├── archive/                      # Archived/cold notes
├── templates/                    # Obsidian templates
└── scripts/                      # Sync & management scripts
```

## Sync Process

### From Code → Vault

```bash
# Sync docs/ → vault/knowledge/
bash scripts/obsidian/sync_vault.sh

# Auto-discover and sync project artifacts
python3 scripts/obsidian/obsidian_auto_sync.py
```

### Vault Locations

The system checks these paths in order (first found wins):
1. `antigravity-core/vault/` — **project-local** (this one)
2. `~/Documents/Obsidian Vault/` — user's main vault
3. `~/antigravity-vault/` — standalone vault repo

## Using with Obsidian

1. Open Obsidian
2. Click "Open folder as vault"
3. Navigate to `antigravity-core/vault/`
4. The vault is ready to use

## Plugins

Recommended plugins (configured in `.obsidian/`):
- **Dataview** — query-based views
- **Templater** — advanced templates
- **Calendar** — daily notes integration
- **Graph View** — visual knowledge navigation

## Maintenance

```bash
# Check vault health
python3 vault/scripts/obsidian_health.py  # if available

# Full sync
bash scripts/obsidian/sync_vault.sh
```

---

*Last updated: 2026-04-11 | Vault unified from 3 sources*
