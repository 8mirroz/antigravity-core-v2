# Antigravity Core — Project Context

## Project Overview

**Antigravity Core** is a monorepository implementing an **Agent OS platform** — a multi-agent system for coordinated AI-driven development. The platform provides:

- **Unified Router** — 5-tier task classification (C1–C5) with model routing
- **MCP Servers** — Model Context Protocol servers for filesystem, memory, and search
- **Workflow Engine** — 31 workflow files for automated task execution
- **Agent Memory** — BM25-indexed semantic retrieval system
- **Design System** — Premium UI component library
- **Role Contracts** — 7 YAML-defined agent roles with explicit responsibilities

### Core Architecture

```
┌─────────────────────────────────────────────────────────────┐
│                    configs/orchestrator/                     │
│  router.yaml (v4.1) │ models.yaml │ role_contracts/ │ gates │
└─────────────────────────────────────────────────────────────┘
                            │
                            ▼
┌─────────────────────────────────────────────────────────────┐
│                    Agent OS Runtime                          │
│  UnifiedRouter │ BM25 Memory │ Compressed Templates T1–T7   │
└─────────────────────────────────────────────────────────────┘
                            │
            ┌───────────────┼───────────────┐
            ▼               ▼               ▼
    ┌────────────┐  ┌────────────┐  ┌────────────┐
    │   MCP      │  │  Workflows │  │   Skills   │
    │  Servers   │  │  (31 files)│  │  (20 packs)│
    └────────────┘  └────────────┘  └────────────┘
```

### Task Routing System

| Tier | Name | Path | Agents | Max Tools | Human Audit |
|------|------|------|--------|-----------|-------------|
| C1 | Trivial | Fast Path | 1 | 8 | No |
| C2 | Simple | Fast Path | 1 | 12 | No |
| C3 | Medium | Quality Path | 2 | 20 | No |
| C4 | Complex | Swarm Path | 3 | 30 | Yes |
| C5 | Critical | Swarm Path | 3 | 50 | Yes |

**Task Types:** T1 (Config), T2 (Fix), T3 (Implement), T4 (Architect), T5 (Research), T6 (Design), T7 (Telegram)

---

## Directory Structure

```
antigravity-core/
├── configs/                    # Configuration & governance
│   ├── orchestrator/           # router.yaml, models.yaml, role_contracts/, completion_gates.yaml
│   ├── rules/                  # WORKSPACE_STANDARD.md, AGENT_ONLY.md, TASK_ROUTING.md
│   ├── tooling/                # MCP profiles, model providers
│   └── skills/                 # 20 skill packs (domain + superpowers)
├── repos/                      # Production-ready code
│   ├── packages/agent-os/      # Python runtime (contracts, routing, memory)
│   ├── packages/design-system/ # UI component library
│   ├── mcp/servers/            # MCP server implementations (TypeScript)
│   ├── workflows/              # Workflow definitions
│   ├── data/                   # Data processing tools
│   └── telegram/               # Telegram bots & mini apps
├── .agent/                     # Agent configuration & runtime
│   ├── config/                 # Agent runtime configs
│   ├── memory/                 # BM25 memory store (memory.jsonl)
│   ├── skills/                 # Published skills (from configs/skills/)
│   ├── templates/compressed/   # Prompt templates T1–T7
│   └── workflows/              # 31 workflow files
├── docs/                       # Documentation & knowledge
│   ├── adr/                    # Architecture Decision Records (5 ADRs)
│   ├── ki/                     # Knowledge Items (system docs, retrospectives)
│   ├── guides/                 # How-to guides
│   └── patterns/               # Reusable code patterns
├── sandbox/                    # Experimental prototyping
├── templates/                  # Starter kits & boilerplates
├── scripts/                    # CI & quality scripts
├── audit/                      # Audit reports
└── ops/                        # Operational scripts
```

---

## Building and Running

### Prerequisites

- **Node.js:** v22 (see `.nvmrc`)
- **Python:** 3.12 (see `.python-version`)

### Environment Setup

```bash
# Copy environment template
cp .env.example .env

# Install Node.js dependencies
nvm install  # Uses .nvmrc
npm install

# Install Python dependencies
pyenv install  # Uses .python-version
pip install -r repos/packages/agent-os/requirements.txt
```

### Quality Checks

```bash
# Run all quality gates
bash scripts/run_quality_checks.sh

# Individual test suites
python -m pytest repos/packages/agent-os/tests/test_security.py -v
python -m pytest repos/packages/agent-os/tests/test_config_validation.py -v
python -m pytest repos/packages/agent-os/tests/test_routing.py -v
```

### MCP Servers

```bash
# Build all MCP servers
cd repos/mcp/servers
npm run build

# Run filesystem server (example)
npm run start --workspace=@modelcontextprotocol/server-filesystem
```

### Agent OS Commands

```bash
# Publish skills to .agent/skills/
python3 repos/packages/agent-os/scripts/swarmctl.py publish-skills

# Check system health
python3 repos/packages/agent-os/scripts/swarmctl.py doctor
```

### Workflow Execution

Workflows are defined in `.agent/workflows/` (31 files). Execution is handled by the Agent OS runtime based on task routing decisions.

---

## Development Conventions

### Workspace Standards

1. **Placement Rules:**
   - Web apps → `repos/apps/`
   - Telegram bots → `repos/telegram/`
   - Scraping/parsing → `repos/data/`
   - MCP servers → `repos/mcp/`
   - Shared libraries → `repos/packages/`

2. **Sandbox First:** All new work starts in `sandbox/`, moves to `repos/` after validation.

3. **Documentation Requirements:**
   - Any new system behavior → document in `docs/ki/`
   - Any architectural decision → create ADR in `docs/adr/`

### Definition of Done (DoD)

A task is **DONE** only if:

- [ ] `README.md` exists with purpose, install steps, run instructions
- [ ] `.env.example` exists (if env vars are used)
- [ ] Code passes lint/format
- [ ] Errors handled with meaningful messages
- [ ] Minimal happy-path test or script exists
- [ ] Relevant docs updated (`docs/ki/` or `docs/adr/`)

### Completion Gates by Tier

| Gate | C1 | C2 | C3 | C4 | C5 |
|------|----|----|----|----|----|
| Tests Required | No | Yes | Yes | Yes | Yes |
| Retrospective | No | No | Yes | Yes | Yes |
| Code Review | No | No | Yes | Yes | Yes |
| Pattern Extraction | No | No | No | Yes | Yes |
| Human Audit | No | No | No | Yes | Yes |
| ADR Update | No | No | No | No | Yes |
| Council Review | No | No | No | No | Yes |

### Coding Standards

**Python (Agent OS):**
- Type hints required
- Explicit error handling (no silent failures)
- Structured logging via `observability.py`
- Test coverage for C2+ tasks

**TypeScript (MCP Servers):**
- TypeScript strict mode
- Zod validation for all inputs
- Rate limiting + audit logging mandatory
- Path validation per ADR-005

**Frontend (Design System):**
- TypeScript-first
- Dark mode by default
- Premium aesthetics (glassmorphism, depth, gradients)
- Smooth micro-interactions

### Language Policy

- **Technical output:** English
- **System reports & communication:** Russian (per `RULES.md`)
- **Technical terms/commands:** English (as required by tools)

---

## Key Configuration Files

| File | Purpose |
|------|---------|
| `configs/orchestrator/router.yaml` | Task routing (C1–C5 tiers, model aliases) |
| `configs/orchestrator/models.yaml` | Model registry with aliases |
| `configs/orchestrator/role_contracts/` | 7 agent role definitions |
| `configs/orchestrator/completion_gates.yaml` | DoD requirements by tier |
| `configs/rules/WORKSPACE_STANDARD.md` | Canonical workspace rules |
| `configs/rules/AGENT_ONLY.md` | Agent-specific rules |
| `configs/rules/TASK_ROUTING.md` | Task type reference |
| `.agent/memory/memory.jsonl` | BM25-indexed agent memory |
| `.agent/templates/compressed/` | Prompt templates T1–T7 |

---

## Model Stack

**Primary Builders:**
- `AGENT_MODEL_BUILDER_A`: deepseek/deepseek-v3:free
- `AGENT_MODEL_BUILDER_B`: google/gemini-2.0-flash-exp:free
- `AGENT_MODEL_BUILDER_C`: qwen/qwen3-next-80b-a3b-instruct:free

**Specialized:**
- Reviewer: mistralai/mistral-small-24b-instruct-2501:free
- Orchestrator: deepseek/deepseek-v3:free
- Council: deepseek/deepseek-r1:free
- Design: qwen/qwen3-next-80b-a3b-instruct:free

---

## Skills System

**Domain Skills (7):**
- design-system-architect, ui-premium, visual-intelligence
- telegram-bot, telegram-miniapp, telegram-payments, e-commerce

**Superpowers (13):**
- systematic-debugging, writing-plans, executing-plans
- verification-before-completion, test-driven-development
- dispatching-parallel-agents, subagent-driven-development
- react-doctor-analyzer, and more

Skills are published from `configs/skills/` to `.agent/skills/` via `swarmctl.py publish-skills`.

---

## Documentation Navigation

| Document | Description |
|----------|-------------|
| `docs/AGENT_ONBOARDING.md` | Agent system overview |
| `configs/rules/WORKSPACE_STANDARD.md` | Workspace structure rules |
| `docs/adr/ADR-001_routing_consolidation.md` | Routing architecture decision |
| `docs/adr/ADR-002_bm25_over_hnsw.md` | Memory system decision |
| `docs/adr/ADR-005_mcp_security.md` | MCP security standards |
| `docs/ki/AGENT_OS_V2_RU.md` | Agent OS v2 documentation (Russian) |
| `docs/ki/TRANSFORMATION_2026_Q1.md` | Q1 2026 transformation metrics |

---

## Troubleshooting

**Model not found during routing:**
- Check `configs/orchestrator/router.yaml` — model must be in tier list
- Check `configs/orchestrator/models.yaml` — alias must be defined

**Agent violates role contract:**
- Review `configs/orchestrator/role_contracts/<role>.yaml`
- Ensure prompt references the contract

**MCP server rejects request:**
- Check rate limit (may be exceeded)
- Verify path validation — must be within allowed directory
- Check audit log for rejection details

**Memory retrieval fails:**
- BM25 uses lexical matching — rephrase query
- Check `.agent/memory/memory.jsonl` for data presence

**Quality checks fail:**
- Run `bash scripts/run_quality_checks.sh` locally
- Check output for specific errors

---

## CLI Tools Integration

Antigravity Core integrates **6 AI CLI tools** for task execution:

| CLI | Version | Status | Best For |
|-----|---------|--------|----------|
| **opencode** | 1.2.21 | ✅ Ready | C1-C3, fast path |
| **qwen** | 0.12.0 | ✅ Ready | C1-C4, best quality |
| **codex** | 0.98.0 | ⚠️ Auth Required | C3-C5, syntax verification |
| **kilo** | 0.26.1 | ⚠️ Config Required | C2-C5, mode-based |
| **cline** | 2.2.2 | ⚠️ Auth Required | C2-C3, plan/act modes |
| **bonsai** | 0.4.3 | ⚠️ Config Required | C1-C2, simple tasks |

### Quick Start

```bash
# Check all CLI tools
bash scripts/cli_tools_check.sh

# Setup required CLIs
bash scripts/setup_kilo.sh    # Provider selection
bash scripts/setup_cline.sh   # Authentication
bash scripts/setup_bonsai.sh  # Configuration
```

### Usage Examples

```bash
# Opencode (free, no config)
opencode run "Create a Python function..."

# Qwen (free, best quality)
qwen -y "Create a Python function..."

# Codex (premium, syntax verified)
cd my-repo && codex exec --full-auto "Create a Python function..."

# Kilo (mode-based)
kilo --auto --mode code "Create a Python function..."
```

### CLI Routing Matrix

| Tier | Primary | Fallback | Premium |
|------|---------|----------|---------|
| C1 | opencode | qwen | — |
| C2 | qwen | opencode | kilo (code) |
| C3 | qwen | codex | kilo (code+review) |
| C4 | codex | kilo (orchestrator) | codex+review |
| C5 | codex | kilo (full cycle) | codex+review+council |

### Related Documentation

- `docs/ki/CLI_TOOLS_AUDIT_2026-03-11.md` — Full audit report
- `docs/ki/CLI_INTEGRATION_SUMMARY.md` — Integration summary
- `configs/tooling/cli_tools.json` — CLI profiles configuration
- `.agent/workflows/cli-*.md` — CLI-specific workflows

---

## Related Files

- `README.md` — High-level project overview (Russian)
- `RULES.md` — Entry point to rules hierarchy
- `.env.example` — Environment variable template
- `.gitignore` — Standard ignore patterns
- `PHASE_04_MCP_REPORT.md` — Recent MCP optimization report
