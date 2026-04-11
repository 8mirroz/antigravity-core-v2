# 🌌 Antigravity Core - Complete Codebase Exploration

## Executive Summary

**Antigravity Core** is a production-grade **Agent OS Platform** — a multi-agent autonomous development system with intelligent task routing, semantic memory, MCP servers, and a premium design infrastructure. This is **not a framework** but a **running platform** designed for coordinated multi-agent execution.

**Status**: Production (v5.0.0-alpha)  
**Core Tiers**: C1–C5 (task complexity classification)  
**Roles**: 7 defined agent roles  
**Workflows**: 40+ workflow definitions  
**Skills**: 29+ publishable skill packs  
**Languages**: Python 3.12+, TypeScript/Node.js 22, YAML configs

---

## 1. Project Structure

### Root Directory Organization
```
antigravity-core/
├── configs/                    # 🎯 Governance & routing (CRITICAL)
├── repos/                      # 📦 Production code packages
├── .agent/                     # 🤖 Agent runtime & published skills
├── .claude/                    # 🔧 Claude Code configuration
├── docs/                       # 📚 Documentation & knowledge base
├── scripts/                    # 🔨 Tooling & automation
├── templates/                  # 🏗️ Starter kits & boilerplates
├── sandbox/                    # 🧪 Experimental prototyping
├── .github/                    # 🚀 CI/CD workflows
└── Makefile                    # Command interface
```

### Core Directories

#### `configs/` — System Governance (15 subdirectories)
**Purpose**: Single source of truth for routing, roles, skills, and rules
- **orchestrator/** — Router (v4.2), models.yaml, role_contracts, completion gates
- **rules/** — Workspace standards (AGENT_ONLY.md, TASK_ROUTING.md, SECURITY_RULES.md)
- **skills/** — 22 skill domains with superpowers
- **tooling/** — MCP profiles, provider adapters
- **registry/** — Workflow definitions, schemas
- **global/** — Region profiles, quality gates, observability
- **personas/** — Agent identity definitions
- **policies/** — Autonomy & approval policies

#### `repos/` — Production Code
```
repos/
├── packages/
│   ├── agent-os/              # 🐍 Core Python runtime (22 modules)
│   ├── design-system/         # 🎨 Premium UI components (Python + TypeScript)
│   ├── mcp-profile-manager/   # MCP configuration (Node.js)
│   ├── mcp_context/           # MCP context provider
│   ├── memfree/               # Memory & knowledge base
│   ├── tools/                 # Utility toolchain
│   └── shared/                # Shared libraries
├── mcp/                       # Model Context Protocol servers
│   ├── lightrag/              # 🧠 LightRAG knowledge base (Node.js)
│   └── awesome-mcp-servers/   # MCP server registry
├── workflows/                 # Workflow definitions
├── apps/                      # Web & Telegram apps
├── data/                      # Data processing utilities
└── skills/                    # Deprecated (use configs/skills/)
```

#### `.agent/` — Agent Runtime
```
.agent/
├── config/                    # Runtime configuration files
├── memory/                    # 🧠 BM25-indexed memory store
│   ├── working_memory.json    # Session context (24h TTL)
│   ├── build-library/         # Indexed task history
│   └── semantic/              # Embeddings (LightRAG)
├── skills/                    # 38 published skill packs
├── templates/                 # Prompt templates T1–T7
├── workflows/                 # Symlink to repos/workflows/
├── evolution/                 # Agent learning & adaptation
└── runtime/                   # Execution logs & outputs
```

#### `docs/` — Knowledge Base (23 directories)
- **adr/** — Architecture Decision Records (6 ADRs + 8 extensions)
- **ki/** — Knowledge Items (retrospectives, system docs)
- **guides/** — 31 how-to guides (implementation, debugging, patterns)
- **patterns/** — Code patterns & best practices
- **adr/** — ADRs for architectural decisions
- **reports/** — Audit reports & metrics
- **wiki/** — Internal wiki pages

---

## 2. Build System

### Makefile (Primary Interface)
```bash
# Setup
make install                    # Install Node.js + Python dependencies (uv)

# Testing (via Reliability Platform)
make test-all                   # All tests
make test-unit                  # Unit tests only
make test-contract              # Contract tests
make test-integration           # Integration tests
make test-smoke                 # Quick smoke tests
make test-governance            # Governance checks
make test-benchmark             # Performance benchmarks

# Quality Gates
make quality                    # Run quality checks (linting, formatting)
make doctor                     # System health check

# Auto-update Cycle
make update                     # AutoUpdateEngine (drift + kill-switch + memory)
make drift                      # Drift detection only
make self-improve               # update + test-smoke

# LightRAG Commands
make lightrag-build             # Build knowledge base
make lightrag-query Q="..."     # Query knowledge base
make lightrag-ingest FILE=path  # Ingest documents
```

### Python Setup (Agent OS)

**Location**: `repos/packages/agent-os/`

**Build Tool**: UV (modern Python package manager)
```bash
cd repos/packages/agent-os
uv sync                         # Install dependencies
uv run pytest                   # Run tests
```

**pyproject.toml** (Key dependencies)
```toml
[project]
name = "antigravity-agent-os"
version = "0.2.0"
requires-python = ">=3.12"
dependencies = ["PyYAML>=6.0,<7.0"]

[tool.setuptools]
package-dir = {"" = "src"}
```

**Package Structure**: `src/agent_os/` (57 modules)
- Core runtime modules (agent_runtime.py, routing, memory)
- Specialized systems (auto_update_engine, kill_switch, intelligence)
- Memory subsystem (memory_store.py, retrieval, policy layer)
- Router adapters & escalation logic

### Node.js Setup (MCP & Design System)

**Packages**:
- `repos/packages/mcp-profile-manager/` — npm install
- `repos/packages/mcp_context/` — npm install
- `repos/mcp/lightrag/` — npm install

**Design System**: Python + TypeScript
```bash
cd repos/packages/design-system
uv sync || pip install -r requirements.txt
```

---

## 3. Test Setup

### Test Framework: pytest + Custom Reliability Platform

**Test Directory**: `repos/packages/agent-os/tests/` (98 test files)

**Test Suites**:
1. **Unit Tests** — Individual module tests (test_*.py)
2. **Contract Tests** — Interface/specification compliance
3. **Integration Tests** — `tests/integration/` (cross-module)
4. **Smoke Tests** — Quick sanity checks
5. **Governance Tests** — Compliance checks
6. **Benchmark Tests** — Performance regression
7. **Regression Tests** — Historical issue verification

**Key Test Files**:
- `conftest.py` — Pytest fixtures & configuration
- `pytest.ini` — Test discovery (testpaths = tests, pythonpath = src)
- `test_agent_runtime_dispatch.py` — Core routing tests (32KB)
- `test_memory.py` — Memory subsystem tests
- `test_eggent_router_adapter.py` — Router adapter tests
- `test_analyze_benchmark.py` — Benchmark analysis
- `test_auto_update_engine.py` — AutoUpdateEngine tests

**Coverage**: `.coverage` file shows 69KB of coverage data

**Reliability Orchestrator**: `scripts/reliability_orchestrator.py`
```bash
python3 repos/packages/agent-os/scripts/reliability_orchestrator.py run --suite unit
python3 repos/packages/agent-os/scripts/reliability_orchestrator.py run --profile all_non_benchmark
python3 repos/packages/agent-os/scripts/reliability_orchestrator.py report
```

**Testing Philosophy**:
- Production-grade contracts (T1-T7 templating, router validation)
- Ralph Loop integration (iterative quality improvement)
- Governance gates (compliance verification)

---

## 4. Linting & Formatting

### Quality Checks Script
```bash
bash scripts/run_quality_checks.sh          # Full suite
bash scripts/run_quality_checks.sh --quick  # Quick checks
```

### Quality Tools
- **Python Linting**: Pytest, type checking (via pyrightconfig.json)
- **YAML Validation**: Router.yaml, models.yaml, role contracts
- **Configuration Validation**: `test_config_validation.py`
- **Governance Compliance**: `test_governance.py`

### Configuration Files
- `pyrightconfig.json` — Python type checking
- `pytest.ini` — Test discovery configuration
- `.gitignore` — Git exclusions (106 bytes)

### Post-Tool Hooks (Claude Code Harness)
**From `.claude/settings.json`**:
```json
"PostToolUse": [{
  "matcher": "Write|Edit|MultiEdit",
  "hooks": [{
    "type": "command",
    "command": "bash scripts/run_quality_checks.sh --quick 2>/dev/null || true"
  }]
}]
```
⚠️ **Important**: Quality checks auto-run after file writes

---

## 5. Architecture & Frameworks

### Core Architecture (3-Layer Model)

```
┌─────────────────────────────────────────────────────┐
│          Task Classification & Routing               │
│  Request → C1–C5 Tier → Intent Mapping (T1–T7)     │
└──────────────┬──────────────────────────────────────┘
               │
┌──────────────▼──────────────────────────────────────┐
│         Strategic Arbitration Layer                  │
│  routing_policy.yaml → region_profiles.yaml          │
│  → platform_mode.yaml (consumer/pro/hybrid)          │
└──────────────┬──────────────────────────────────────┘
               │
┌──────────────▼──────────────────────────────────────┐
│            Routing Engine (v4.2)                     │
│  router.yaml (source of truth) → Model Alias         │
│  → Fallback Chain → Workflow Assignment              │
└──────────────┬──────────────────────────────────────┘
               │
     ┌─────────┼─────────┐
     ▼         ▼         ▼
  ┌──────┐  ┌──────┐  ┌──────┐
  │ MCP  │  │ Work-│  │Skills│
  │Servers  │ flows│  │Packs │
  └──────┘  └──────┘  └──────┘
```

### Task Routing Matrix (C1–C5)

| Tier | Complexity | Files | Deps | Workflow | Primary Model | Max Tools | Human Audit |
|------|-----------|-------|------|----------|---------------|-----------|-------------|
| C1 | Trivial | 1 | None | path-fast | $MODEL_LOCAL_COMPACT | 8 | No |
| C2 | Simple | 1-3 | Local | path-fast | $MODEL_LOCAL_MULTIPURPOSE | 12 | No |
| C3 | Medium | 3-10 | Yes | path-quality | $MODEL_ENGINEER_PRIMARY | 20 | No |
| C4 | Complex | Cross-domain | API | path-swarm | $MODEL_ARCHITECT_PRIMARY | 35 | **Yes** |
| C5 | Critical | Security/infra | High | path-swarm | $MODEL_ARCHITECT_PRIMARY | 50 | **Yes** + Council |

### Task Types (T1–T7)

| Type | Name | Example | Domain |
|------|------|---------|--------|
| T1 | Config | Add env var, update YAML | Configuration |
| T2 | Fix | Bug fix, regression | Bug Fix |
| T3 | Implement | Feature, new function | Development |
| T4 | Architect | System design, API | Architecture |
| T5 | Research | Investigation, exploration | Analysis |
| T6 | Design | UI/UX, visual | Design |
| T7 | Telegram | Bot command, mini-app | Telegram |

### Key Frameworks & Libraries

#### Python (Core Runtime)
- **PyYAML** — Configuration parsing
- **pytest** — Testing framework
- **uv** — Package manager (replacement for pip/venv)
- **Python 3.12+** — Runtime requirement

**Core Modules** (`src/agent_os/`):
- `agent_runtime.py` (33KB) — Main execution engine
- `memory_store.py` (20KB) — Semantic memory system
- `auto_update_engine.py` (17KB) — Self-improvement loop
- `eggent_algorithm.py` (12KB) — Task escalation
- `eggent_router_adapter.py` (9KB) — Router interface

#### TypeScript/Node.js
- **LightRAG** — Knowledge base with graph embeddings
- **MCP Profile Manager** — Model Context Protocol configuration
- **Design System** — Premium UI components (TypeScript + Python)

#### YAML Configuration
- **router.yaml** (v4.2) — Unified routing specification
- **models.yaml** — Model aliases & fallback chains
- **role_contracts/** — 7 agent role definitions
- **completion_gates.yaml** — Quality gates & review criteria

### Unified Router Specification

**Source**: `configs/orchestrator/router.yaml`

```yaml
version: "4.2"
routing:
  tiers:
    C1: # Trivial tasks
      workflow: "configs/registry/workflows/path-fast.yaml"
      primary_model: "$MODEL_LOCAL_COMPACT"
      fallback_chain: ["$MODEL_FAST_PRIMARY", "$MODEL_LOCAL_MULTIPURPOSE"]
      max_tools: 8
      
    C5: # Critical tasks
      workflow: "configs/registry/workflows/path-swarm.yaml"
      primary_model: "$MODEL_ARCHITECT_PRIMARY"
      human_audit_required: true
      council_required: true
      
  ralph_loop:
    global_enabled: true
    min_complexity: "C3"
    scoring_threshold: 0.85
```

### Memory Architecture

**4-Layer TTL Model**:

```
HOT   (24h)   → working_memory.json (session context)
WARM  (7d)    → .agent/skills/, build-library/ (BM25 indexed)
COLD  (∞)     → $VAULT_PATH (semantic + graph via LightRAG)
FROZEN        → Obsidian vault with NotebookLM integration
```

**Memory Store**: `repos/packages/agent-os/src/agent_os/memory_store.py`
- JSONL format (concurrent-write safe)
- BM25 indexing for full-text retrieval
- LightRAG semantic embedding integration
- Hybrid retrieval (keyword + semantic)

---

## 6. AI Assistant Instructions

### Existing AI Assistant Configuration Files

#### `.claude/settings.json` ✅ (exists)
Claude Code configuration with:
- Permissions: Git, npm, python, file I/O allowed
- Protected paths: configs/rules/, router.yaml, models.yaml
- Post-tool hooks: Auto-run quality checks after writes
- Session lifecycle: Vault sync on exit

#### `AGENTS.md` ✅ (Critical)
> **Entry point for all autonomous agents**
- Zero Law: Production or Nothing
- 4 Layers of Knowledge (progressive disclosure)
- Non-negotiable rules
- Classification matrix

#### `RULES.md` ✅ (Entry point)
- Read order: WORKSPACE_STANDARD.md → AGENT_ONLY.md → BUILD_PROFILE.md
- Language policy: Russian for reports, English for technical
- How to run Agent OS v2

#### `QWEN.md` ✅ (Qwen-specific)
- Qwen CLI adapter configuration
- Integration patterns
- Memory backends (JSONL, memU Cloud)

#### Rule Files (11 total, in `configs/rules/`)
1. **WORKSPACE_STANDARD.md** — Directory structure, file naming, commit conventions
2. **AGENT_ONLY.md** — Agent-exclusive rules, forbidden operations
3. **TASK_ROUTING.md** — How tasks flow through C1–C5
4. **SECURITY_RULES.md** — Secret handling, access control
5. **BUILD_PROFILE.md** — Build system rules
6. **META_PROMPT.md** — System prompt guidelines
7. **ENGINEERING_STANDARDS.md** — Code quality standards
8. **LEGACY_CODE_PROTECTION.md** — Backward compatibility rules
9. **GLOBAL_RULE_RU.md** — Russian language supplements
10. **ANTI_CHAOS.md** — Chaos prevention (no temp files, no hacks)

#### No .cursorrules or .cursor/rules/ found
(But .claude/settings.json provides equivalent functionality)

#### No GitHub Copilot Instructions
(CI/CD uses OpenClaude workflow instead)

---

## 7. README Content

### Main README.md (23 KB)

**Overview**:
- Agent OS Platform description
- 8 core capabilities with status badges
- 3-minute quick start
- 10-minute setup guide
- System architecture diagrams
- Task routing matrix
- Role contracts (7 defined roles)
- CLI tools integration (8 tools)
- Skills catalog
- Workflow definitions
- Memory layers
- MCP servers
- Quality gates

**Key Sections**:
1. **What Is This** — Platform vs framework distinction
2. **Quick Start** — Workspace rules, health check, skill discovery
3. **10-Minute Setup** — Environment, dependencies, quality gates, execution examples
4. **System Architecture** — Execution flow, task routing, strategic arbitration
5. **Agent Roles** — 7 YAML-defined roles (Creator, Escalator, etc.)
6. **Workflow Definitions** — 40+ workflows for automated execution
7. **Memory Layers** — HOT/WARM/COLD/FROZEN TTL model
8. **MCP Servers** — Model Context Protocol implementations
9. **Quality Gates** — Completion criteria & governance
10. **Skills Catalog** — 29+ publishable skill packs

### AGENTS.md (Navigation & Protocol)
- Entry point for all agents
- 4-layer knowledge structure (progressive disclosure)
- Non-negotiable rules (production-grade, architectural integrity)
- Classification matrix

### QWEN.md (Project Context)
- Project overview (monorepository architecture)
- Directory structure
- Build system documentation
- Testing framework
- Linting/formatting tools
- Architecture explanation
- Memory layers
- Workflow system

---

## 8. CI/CD Configuration

### GitHub Actions Workflows (2 workflows in `.github/workflows/`)

#### 1. **test.yml** (Reliability Platform)
```yaml
name: Reliability Platform
on:
  push: [main, develop, feat/**]
  pull_request: [main, develop]
  schedule: "0 */6 * * *"  # Every 6 hours
  workflow_dispatch

jobs:
  contract:          # Contract testing
  unit:              # Unit tests
  integration:       # Integration tests
  smoke:             # Quick validation
  governance:        # Compliance checks
  benchmark:         # Performance tests
```

**Trigger Strategy**:
- **Push** to main/develop/feat/* branches
- **Pull Requests** to main/develop
- **Scheduled**: Every 6 hours (drift detection)
- **Manual**: workflow_dispatch

#### 2. **openclaude-review.yml** (PR Review)
```yaml
name: openclaude-review
on:
  pull_request:
    types: [opened, synchronize]

jobs:
  review:            # Automated PR review via OpenClaude
```

**Concurrency**:
- Workflow group-based concurrency
- Cancel in-progress runs on new commits

### Quality Gates

**Location**: `configs/orchestrator/completion_gates.yaml`

Governance criteria for each tier:
- Code coverage thresholds
- Performance benchmarks
- Security checks
- Documentation requirements

---

## 9. Key Entry Points & Important Files

### Executable Entry Points

1. **ag-auto** (162 bytes)
   - Executable wrapper script
   - Direct agent invocation

2. **scripts/zera/zera-command.sh**
   - Symlink to zera/zera-command.sh
   - ZERA (self-evolution) command interface

3. **Makefile** (4960 bytes)
   - Primary CLI interface
   - 30+ commands for testing, building, quality

### Critical Configuration Files

| File | Purpose | Size | Status |
|------|---------|------|--------|
| `configs/orchestrator/router.yaml` | Routing source of truth | 7KB | ✅ Active |
| `configs/orchestrator/models.yaml` | Model alias mapping | 4KB | ✅ Active |
| `configs/rules/WORKSPACE_STANDARD.md` | Directory/file standards | 5KB | ✅ Active |
| `configs/rules/AGENT_ONLY.md` | Agent-exclusive rules | 4KB | ✅ Active |
| `repos/packages/agent-os/pyproject.toml` | Python build config | 415 bytes | ✅ Active |
| `.claude/settings.json` | Claude Code harness | 1.3KB | ✅ Active |
| `VERSION` | Release version | 23 bytes | ✅ v5.0.0-alpha |

### Important Python Modules

**Core Runtime** (`repos/packages/agent-os/src/agent_os/`):
- `__init__.py` — Module entry point, version export
- `agent_runtime.py` — Main execution engine (33KB)
- `memory_store.py` — Semantic memory system (20KB)
- `auto_update_engine.py` — Self-improvement (17KB)

**Routing & Escalation**:
- `eggent_algorithm.py` — Task escalation logic (12KB)
- `eggent_router_adapter.py` — Router integration (9KB)
- `eggent_profile_loader.py` — Profile loading (7KB)
- `eggent_escalation.py` — Escalation rules (4KB)

**Memory & Intelligence**:
- `memory/` — Subdirectory (7 modules)
- `intelligence/` — Subdirectory (4 modules)
- `memory_policy_layer.py` — Policy enforcement (5KB)

**Background Operations**:
- `background_scheduler.py` — Task scheduling (11KB)
- `background_jobs.py` — Job execution (5KB)
- `auto_update_engine.py` — Drift detection & update

---

## 10. Monorepo Structure

### Is This a Monorepo? **YES** ✅

**Structure**:
```
repos/
├── packages/          # NPM/Python packages (8)
├── mcp/               # MCP servers & integrations
├── workflows/         # Workflow definitions
├── apps/              # Web & Telegram applications
├── data/              # Data processing utilities
└── skills/            # Skill implementations
```

### Workspaces

**Python Packages** (managed by uv):
- `repos/packages/agent-os/` — Core runtime
- `repos/packages/design-system/` — UI components
- `repos/packages/memfree/` — Knowledge base

**Node.js Packages** (npm):
- `repos/packages/mcp-profile-manager/`
- `repos/packages/mcp_context/`
- `repos/mcp/lightrag/`

### Dependency Management

**Python**: UV (unified package manager)
```
repos/packages/agent-os/
├── pyproject.toml
├── uv.lock           # Lockfile (concurrent-safe)
└── requirements.txt
```

**Node.js**: npm (per-package)
```
repos/packages/mcp-profile-manager/
├── package.json
└── package-lock.json
```

### Cross-Workspace Dependencies

- `agent-os` → design-system (UI components)
- `mcp-profile-manager` → agent-os (runtime)
- `lightrag` → agent-os memory (integration)

---

## Environment Variables (.env.example)

### Required API Keys
```env
GITHUB_PERSONAL_ACCESS_TOKEN=     # GitHub integration
CONTEXT7_API_KEY=                 # Context provider
NOTION_TOKEN=                     # Notion API
COMPOSIO_API_KEY=                 # Composio integration
OPENROUTER_API_KEY=               # OpenRouter fallback
PERPLEXITY_API_KEY=               # Perplexity search
```

### Optional Services
```env
MEMORY_BACKEND=jsonl              # JSONL or memU Cloud
MEMU_API_KEY=                     # memU Cloud backend
VAULT_PATH=~/antigravity-vault    # Obsidian vault
DESIGN_SYSTEM_DATA_PATH=repos/...# Design system data
NOTEBOOKLM_AUTH_JSON=             # NotebookLM auth
```

### LLM Providers
```env
GEMINI_API_KEY=                   # Google Gemini
CLOUDFLARE_API_TOKEN=             # Cloudflare Workers
GROQ_API_KEY=                     # Groq inference
HF_TOKEN=                         # Hugging Face
```

---

## Development Workflow

### 1. Environment Setup
```bash
# Copy example config
cp .env.example .env

# Install dependencies
make install

# Verify system health
make doctor
```

### 2. Development Cycle
```bash
# Edit code in repos/, .agent/, or docs/

# Auto-quality checks run on file write
# (via .claude/settings.json PostToolUse hook)

# Manual quality check
make quality

# Run tests
make test-smoke              # Quick
make test-unit               # Comprehensive
make test-all                # Everything
```

### 3. Contribution Flow
```bash
# Branch from main
git checkout -b feat/my-feature

# Make changes (triggers auto-quality)

# Commit
git add .
git commit -m "feat: description"

# Push & create PR
git push origin feat/my-feature
# → Opens PR → openclaude-review workflow triggers
#   → test.yml runs reliability platform
#   → Governance gates validate
```

### 4. Agent Skill Publishing
```bash
# Update configs/skills/ACTIVE_SKILLS.md
# to list new/updated skills

# Publish to .agent/skills/
python3 repos/packages/agent-os/scripts/swarmctl.py publish-skills

# Verify manifest
cat .agent/skills/.active_set_manifest.json
```

---

## Project Maturity & Status

### Readiness Indicators ✅
- Production-grade codebase (no TODOs/hacks)
- Comprehensive test coverage (69KB .coverage file)
- Governance gates in place
- 6+ ADRs (Architecture Decision Records)
- Self-improvement loops (AutoUpdateEngine)
- Memory persistence (BM25 + LightRAG)

### Version & Release Info
- **Core Version**: v5.0.0-alpha.2026-04-08
- **Agent OS Version**: 0.2.0
- **Router Version**: 4.2
- **Node.js**: v22 (.nvmrc)
- **Python**: 3.12+ (.python-version)

### Active Development
- Last commit: Apr 10, 22:10 UTC
- Active branches: main, develop, feat/**
- Scheduled CI: Every 6 hours
- Recent PRs: Multiple in-flight

---

## Critical Gotchas & Rules

### 🚫 Forbidden Operations
1. ❌ No `rm -rf /` (duh)
2. ❌ No piping curl/wget to bash
3. ❌ No modifications to `configs/rules/*`
4. ❌ No direct edits to router.yaml or models.yaml
5. ❌ No temp files or hacks (ANTI_CHAOS.md)

### ✅ Required Practices
1. ✅ Production-grade code only
2. ✅ Tests for all features (C3+ requires tests)
3. ✅ Architectural integrity — understand before modifying
4. ✅ Premium by default (no generic UI, no lazy defaults)
5. ✅ Document all decisions (ADRs for architecture)

### 🔒 Protected Paths
- `configs/rules/**` — Cannot write
- `configs/orchestrator/router.yaml` — Cannot write
- `configs/orchestrator/models.yaml` — Cannot write

---

## Quick Reference Commands

```bash
# Setup & Health
make install                      # Install all dependencies
make doctor                       # System health check

# Testing
make test-smoke                   # Quick validation
make test-unit                    # Unit tests
make test-all                     # Full suite
make test-governance              # Compliance checks

# Quality
make quality                      # Linting & formatting
bash scripts/run_quality_checks.sh

# Auto-update
make self-improve                 # update + smoke tests
make drift                        # Drift detection only

# Skills
python3 repos/packages/agent-os/scripts/swarmctl.py publish-skills
python3 repos/packages/agent-os/scripts/swarmctl.py doctor

# LightRAG
make lightrag-build               # Build knowledge base
make lightrag-query Q="question"  # Query knowledge base
make lightrag-ingest FILE=path    # Ingest document

# Git Workflow
git checkout -b feat/name         # Create feature branch
git add .                         # Stage changes
git commit -m "type: description" # Commit
git push origin feat/name         # Push & create PR
```

---

## Summary Table

| Aspect | Details |
|--------|---------|
| **Project Type** | Agent OS Platform (multi-agent orchestration) |
| **Languages** | Python 3.12+, TypeScript/Node 22, YAML, Shell |
| **Build System** | Makefile + UV (Python) + npm (Node) |
| **Testing** | pytest + Reliability Orchestrator (custom) |
| **Linting/Format** | Auto-run via .claude/settings.json hooks |
| **Package Manager** | UV (Python), npm (Node) |
| **Test Coverage** | 69KB .coverage; unit/contract/integration/smoke/governance/benchmark |
| **Memory System** | BM25 + LightRAG (4-layer TTL model) |
| **Router Version** | 4.2 (YAML-based, source of truth) |
| **Task Tiers** | C1–C5 (Trivial → Critical) |
| **Task Types** | T1–T7 (Config → Telegram) |
| **Agent Roles** | 7 defined (Creator, Escalator, etc.) |
| **Skills** | 38 published packs in .agent/skills/ |
| **Workflows** | 40+ definitions in .agent/workflows/ |
| **CI/CD** | GitHub Actions (reliability + PR review) |
| **Monorepo** | ✅ Yes (packages, mcp, workflows, apps) |
| **Config Format** | YAML (router, models, roles, rules) |
| **Documentation** | Markdown (README, AGENTS, rules, guides, ADRs) |
| **Status** | Production (v5.0.0-alpha) |
| **Last Updated** | Apr 10, 2026 |

