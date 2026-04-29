# 🌌 Antigravity Core — Quick Reference Card

## One-Page Overview

```
┌────────────────────────────────────────────────────────────────────┐
│                     ANTIGRAVITY CORE PLATFORM                       │
│              Multi-Agent Autonomous Development System              │
│                                                                      │
│  Version: 5.0.0-alpha  │  Python 3.12+  │  Node 22  │  YAML Config │
└────────────────────────────────────────────────────────────────────┘
```

### Core Identity
- **What**: Agent OS Platform (not a framework)
- **Purpose**: Multi-agent task orchestration with semantic memory
- **Status**: Production (v5.0.0-alpha.2026-04-08)
- **Architecture**: 3-layer routing → MCP Servers → Workflows/Skills

---

## Directory Quick Map

```
root/
├── configs/           ← 🎯 GOVERNANCE (router.yaml, rules, skills)
├── repos/             ← 📦 CODE (agent-os, design-system, mcp, workflows)
├── .agent/            ← 🤖 RUNTIME (skills, memory, workflows, config)
├── docs/              ← 📚 KNOWLEDGE (ADRs, guides, patterns)
├── scripts/           ← 🔨 TOOLING (quality, validation, CI)
├── templates/         ← 🏗️ STARTER KITS (nextjs, fastapi, etc.)
├── .claude/           ← 🔧 CLAUDE CODE CONFIG
├── .github/           ← 🚀 CI/CD (test.yml, openclaude-review.yml)
└── Makefile           ← 🎛️ PRIMARY INTERFACE
```

---

## Task Classification System (C1–C5)

### Complexity Tiers

| Tier | Name | Scope | Max Tools | Human Audit | Ralph Loop |
|------|------|-------|-----------|-------------|-----------|
| **C1** | Trivial | 1 file, <50 lines | 8 | ❌ | ❌ |
| **C2** | Simple | 1-3 files, local | 12 | ❌ | ❌ |
| **C3** | Medium | 3-10 files, tests | 20 | ❌ | ✅ (3x) |
| **C4** | Complex | Cross-domain, API | 35 | ✅ | ✅ (5x) |
| **C5** | Critical | Security, payments | 50 | ✅ + Council | ✅ (7x) |

### Task Types (T1–T7)

| T1 | T2 | T3 | T4 | T5 | T6 | T7 |
|----|----|----|----|----|----|----|
| Config | Fix | Implement | Architect | Research | Design | Telegram |

---

## Critical Files You Need to Know

### 🚫 DO NOT EDIT (Protected)
```
configs/rules/**                           # Agent rules
configs/orchestrator/router.yaml           # Routing spec
configs/orchestrator/models.yaml           # Model aliases
```

### ✅ EDIT THESE
```
repos/packages/agent-os/src/               # Core runtime
repos/packages/design-system/              # UI components
docs/                                      # Documentation
.agent/skills/                             # Published skills
.agent/memory/                             # Memory store
```

### 🔍 REFERENCE THESE
```
configs/orchestrator/router.yaml           # Routing source of truth
configs/rules/WORKSPACE_STANDARD.md        # File/dir conventions
configs/rules/AGENT_ONLY.md                # Agent-exclusive rules
AGENTS.md                                  # Agent protocol
.claude/settings.json                      # Claude Code config
```

---

## Build & Test Commands

```bash
# 🔧 Setup
make install                  # Install all dependencies

# ✅ Testing
make test-smoke               # Quick sanity check (3 min)
make test-unit                # Unit tests only
make test-all                 # Full suite (10+ min)
make test-governance          # Compliance checks
make test-benchmark           # Performance tests

# 🏥 Health
make doctor                   # System health check
make quality                  # Linting & formatting

# 🔄 Auto-update
make self-improve             # update + smoke tests
make drift                    # Drift detection only

# 🧠 Memory
make lightrag-build           # Build knowledge base
make lightrag-query Q="q"     # Query knowledge base

# 🚀 Deployment
git checkout -b feat/name     # Create feature branch
git commit -m "feat: desc"    # Commit changes
git push origin feat/name     # Create PR
```

---

## Python Packages (repos/packages/)

| Package | Purpose | Type | Status |
|---------|---------|------|--------|
| **agent-os** | Core runtime (57 modules) | Python | ✅ Active |
| **design-system** | Premium UI components | Python+TS | ✅ Active |
| **mcp-profile-manager** | MCP config | Node.js | ✅ Active |
| **mcp_context** | Context provider | Node.js | ✅ Active |
| **memfree** | Knowledge system | Python | ✅ Active |
| **lightrag** | Semantic KB (graph) | Node.js | ✅ Active |

---

## Core Python Modules

**Location**: `repos/packages/agent-os/src/agent_os/`

| Module | Size | Purpose |
|--------|------|---------|
| `agent_runtime.py` | 33KB | Main execution engine |
| `memory_store.py` | 20KB | Semantic memory system |
| `auto_update_engine.py` | 17KB | Self-improvement loop |
| `eggent_algorithm.py` | 12KB | Task escalation |
| `eggent_router_adapter.py` | 9KB | Router interface |
| `memory/` | dir | 7 memory modules |
| `intelligence/` | dir | 4 intelligence modules |

---

## Memory Architecture

### 4-Layer TTL Model

```
┌─────────────────────────────┐
│ HOT (24h)                   │ → working_memory.json
│ Session context, current    │
├─────────────────────────────┤
│ WARM (7d)                   │ → .agent/skills/ + build-library/
│ BM25-indexed, searchable    │
├─────────────────────────────┤
│ COLD (∞)                    │ → $VAULT_PATH / LightRAG
│ Semantic embeddings + graph │
├─────────────────────────────┤
│ FROZEN (archive)            │ → Obsidian + NotebookLM
│ Historical records          │
└─────────────────────────────┘
```

### Retrieval Strategy
- **BM25** — Keyword-based (fast, recalls)
- **Semantic** — Embedding-based (contextual, LightRAG)
- **Hybrid** — Both together (best coverage)

---

## Routing Flow

```
Request
   ↓
Task Classification (C1–C5 + T1–T7)
   ↓
Strategic Arbitration
   ├─ routing_policy.yaml
   ├─ region_profiles.yaml
   └─ platform_mode.yaml
   ↓
Routing Engine (router.yaml v4.2)
   ├─ Select tier workflow
   ├─ Map to primary model
   ├─ Build fallback chain
   └─ Assign tools budget
   ↓
Execution
   ├─ MCP Servers
   ├─ Workflows
   └─ Skills
```

---

## Agent Roles (7 Total)

Each role has explicit responsibilities defined in `configs/orchestrator/role_contracts/`

1. **Creator** — Code generation
2. **Escalator** — Complexity routing
3. **Memory Keeper** — Knowledge management
4. **Validator** — Quality gates
5. **Observer** — Monitoring
6. **Strategist** — Planning
7. **Executors** — Task execution

---

## Skills (38 Published)

**Location**: `.agent/skills/`

### Key Skill Packs
- `brainstorming` — Ideation
- `claude-code-patterns` — Code templates
- `design-an-interface` — UI/UX
- `dispatching-parallel-agents` — Multi-agent
- `git-guardrails` — Git safety
- `memfree-engine` — Knowledge ops
- `prd-to-plan` — Requirements → Tasks
- `subagent-driven-development` — Delegation
- `test-driven-development` — Testing
- `visual-intelligence` — Image analysis
- `zera-*` — Self-evolution (5 skills)

---

## Workflows (40+)

**Location**: `.agent/workflows/` (symlink to `repos/workflows/`)

### Core Paths
- `path-fast.yaml` — C1/C2 execution
- `path-quality.yaml` — C3 with Ralph loop
- `path-swarm.yaml` — C4/C5 multi-agent

---

## Quality Gates

**File**: `configs/orchestrator/completion_gates.yaml`

Requirements by tier:
- **C1/C2**: Basic checks, no audit
- **C3**: Tests required, 80%+ coverage
- **C4**: Human audit mandatory
- **C5**: Council review mandatory

---

## Rules You Must Know

### Zero Law
> **Production or Nothing**
- No hacks, no "temp" solutions
- Architectural integrity required
- Premium by default
- Zero chaos

### Forbidden Operations (⚠️ HARD BLOCKS)
1. Modify `configs/rules/**`
2. Edit `router.yaml` directly
3. Modify `models.yaml` directly
4. Create temp files (no .tmp, no hacks)
5. Pipe curl/wget to bash

### Required Practices ✅
1. Production-grade code only
2. Tests for C3+ features
3. Document decisions (ADRs)
4. Understand before modifying
5. Premium UI, no lazy defaults

---

## Environment Setup

```bash
# 1. Copy config
cp .env.example .env

# 2. Install
make install

# 3. Verify
make doctor

# 4. Edit code
# Auto-quality checks run on save

# 5. Test
make test-smoke

# 6. Commit & push
git add .
git commit -m "feat: description"
git push origin feat/branch
```

---

## CI/CD Pipeline

### GitHub Actions (2 Workflows)

**test.yml** (Reliability Platform)
```
Triggers: push to main/develop/feat/*, PR, every 6h
Jobs: contract → unit → integration → smoke → governance → benchmark
```

**openclaude-review.yml** (PR Review)
```
Triggers: PR opened/synchronized
Jobs: Automated AI review
```

---

## Important Version Info

```
Core Version:      v5.0.0-alpha.2026-04-08
Agent OS:          0.2.0
Router:            4.2
Python:            3.12+
Node.js:           22
Last Updated:      Apr 10, 22:10 UTC
```

---

## One-Liner Quick Starts

```bash
# Clone & setup
git clone <repo> && cd antigravity-core && make install && make doctor

# Run tests
make test-smoke && make test-unit

# Publish skills
python3 repos/packages/agent-os/scripts/swarmctl.py publish-skills

# Query knowledge base
make lightrag-query Q="your question here"

# Check what needs fixing
make quality

# See all available commands
make help 2>/dev/null || cat Makefile | grep "^[a-z]"
```

---

## Key Resources

| Resource | Location | Purpose |
|----------|----------|---------|
| **Full Exploration** | `docs/CODEBASE_EXPLORATION.md` | 826-line deep dive |
| **Agent Protocol** | `AGENTS.md` | Required reading for agents |
| **Rules** | `configs/rules/WORKSPACE_STANDARD.md` | File conventions |
| **Routing** | `configs/orchestrator/router.yaml` | Source of truth |
| **ADRs** | `docs/adr/` | Architecture decisions |
| **Guides** | `docs/guides/` | 31+ how-to articles |

---

## Emergency Commands

```bash
# System health check (quick)
make doctor

# Find broken tests
make test-unit 2>&1 | grep FAILED

# Reset quality issues
bash scripts/run_quality_checks.sh

# See memory stats
cat .agent/skills/.active_set_manifest.json | head -20

# Check router version
grep "^version:" configs/orchestrator/router.yaml

# List all skills
ls .agent/skills/ | wc -l

# See recent changes
git log --oneline -10
```

---

## When Something Breaks

```bash
# 1. Check health
make doctor

# 2. Run quality
make quality

# 3. Run smoke tests
make test-smoke

# 4. Check git status
git status

# 5. Review changes
git diff

# 6. Reset if needed
git checkout .  # Local files
git reset HEAD  # Staging area

# 7. Ask for help
grep -r "TODO" repos/packages/agent-os/src/ 2>/dev/null
```

---

## Access Control Cheat Sheet

```
✅ CAN READ
├─ Everything in configs/
├─ Everything in repos/
├─ Everything in .agent/
└─ Everything in docs/

✅ CAN WRITE
├─ repos/**
├─ docs/**
├─ .agent/memory/**
├─ .agent/skills/**
└─ .claude/**

❌ CANNOT WRITE
├─ configs/rules/**
├─ configs/orchestrator/router.yaml
└─ configs/orchestrator/models.yaml
```

---

**Last Updated**: Apr 11, 2026  
**For Full Details**: See `docs/CODEBASE_EXPLORATION.md` (826 lines)
