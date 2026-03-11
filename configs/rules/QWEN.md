# Antigravity Core — QWEN Context

## Project Overview

**Antigravity Core** is a multi-agent development workspace and platform for building production-grade systems. It implements **Agent OS v2** — an adaptive swarm routing system that coordinates multiple AI agents across different complexity tiers.

### Core Purpose
- Provide a structured workspace for rapid prototyping → validation → production deployment
- Enable multi-agent collaboration through defined execution paths (Fast/Quality/Swarm)
- Maintain a design system for premium UI/UX across all products
- Serve as a platform for Telegram bots, MCP servers, data tools, and web applications

### Architecture

```
antigravity-core/
├── configs/          # Global governance, rules, skills, tooling configs
├── docs/             # Knowledge base (KI, ADRs, guides, patterns)
├── repos/            # Production-ready code
│   ├── apps/         # Web applications
│   ├── telegram/     # Telegram bots & mini-apps
│   ├── data/         # Scraping & parsing tools
│   ├── mcp/          # Model Context Protocol servers
│   ├── packages/     # Shared libraries (agent-os, design-system)
│   ├── skills/       # Custom capability modules
│   └── workflows/    # Automated procedures
├── sandbox/          # Experimental prototyping
└── templates/        # Starter kits (Next.js, Telegram, scraping)
```

### Key Components

| Component | Location | Description |
|-----------|----------|-------------|
| **Agent OS v2** | `repos/packages/agent-os/` | Swarm routing, model orchestration, validation scripts |
| **Design System** | `repos/packages/design-system/` | Core design tokens, search engine, generator |
| **Model Router** | `.agent/config/model_router.yaml` | Tier-based model selection (free/light/quality/reasoning) |
| **Active Skills** | `configs/skills/` → `.agent/skills/` | Domain capabilities auto-loaded at runtime |

---

## Building and Running

### Prerequisites
- **Python:** 3.12.x (see `.python-version`)
- **Node.js:** 22.x (see `.nvmrc`)

### Bootstrap Environment
```bash
bash repos/packages/agent-os/scripts/bootstrap_env.sh
```

### Core Commands

**Publish Skills:**
```bash
python3 repos/packages/agent-os/scripts/swarmctl.py publish-skills
```

**Health Check:**
```bash
python3 repos/packages/agent-os/scripts/swarmctl.py doctor
```

**Task Routing:**
```bash
python3 repos/packages/agent-os/scripts/swarmctl.py triage "task description"
python3 repos/packages/agent-os/scripts/swarmctl.py route "task" --task-type T2 --complexity C4
```

**Run Validation:**
```bash
bash repos/packages/agent-os/scripts/run_smoke_checks.sh
bash repos/packages/agent-os/scripts/run_integration_tests.sh
python3 repos/packages/agent-os/scripts/run_regression_suite.py
```

### Environment Variables
Copy `.env.example` to `.env` and populate required keys:
```bash
cp .env.example .env
```

Required: `OPENROUTER_API_KEY`, `GITHUB_PERSONAL_ACCESS_TOKEN`, and others as needed.

---

## Development Conventions

### Workflow (Sandbox → Repos)
1. **Research:** Read `docs/ki/` and existing repos
2. **Prototype:** Build in `sandbox/<project-slug>/`
3. **Validate:** Ensure happy-path works, errors handled
4. **Promote:** Move stable code to `repos/` with README

### Execution Paths (Adaptive Swarm Routing)

| Path | Complexity | Models | Use Case |
|------|------------|--------|----------|
| **Fast Path** | C1–C2 | Free (Gemini/DeepSeek/Qwen) | Quick fixes, minimal context |
| **Quality Path** | C3 | GPT-5.3-Codex + Haiku/Sonnet | Mid-level tasks, balanced quality |
| **Swarm Path** | C4–C5 | Opus 4.6 (Architect) → Parallel Swarm → Review | Complex architecture, security-critical |

### File Creation Rules
- **Allowed:** `sandbox/`, existing repos, `repos/packages/`, `docs/`, `.agent/`
- **Forbidden:** Workspace root, `configs/rules/` (unless explicitly requested)

### Definition of Done (DoD)
A task is complete ONLY if:
- [ ] `README.md` exists with purpose, install, and run instructions
- [ ] `.env.example` exists (if env vars are used)
- [ ] Code passes lint/format (when configured)
- [ ] Errors handled with meaningful messages
- [ ] Minimal happy-path test/script exists
- [ ] Docs updated (`docs/ki/` or `docs/adr/`)

### Naming Conventions
- **Project slugs:** `lowercase-kebab-case` (e.g., `telegram-mini-shop`)
- **Placement:**
  - Web apps → `repos/apps/`
  - Telegram bots → `repos/telegram/`
  - Scrapers → `repos/data/`
  - MCP servers → `repos/mcp/`
  - Shared libs → `repos/packages/`

### Design DNA (Antigravity Premium)
All user-facing products must follow:
- **Dark mode by default** with glassmorphism, depth, gradients
- **Typography:** Inter / Outfit / Roboto with clear hierarchy
- **Motion:** Subtle animations, meaningful hover transitions
- **No generic UI** — premium, modern aesthetics required

### Security Rules
- Never hardcode secrets — use environment variables only
- Never run interactive commands (`vim`, `nano`, REPLs)
- Use heredoc for multi-line files, not `echo`
- Add timeouts to commands that may hang

### Git & Code Standards
- TypeScript-first for frontend
- Modular, composable architecture
- Explicit naming (no magic)
- Type safety mandatory
- One `package.json` per project root
- All code inside `/src`, none at project root

---

## Key Documentation

| Document | Path |
|----------|------|
| Workspace Standards | `configs/rules/WORKSPACE_STANDARD.md` |
| Agent Execution Rules | `configs/rules/AGENT_ONLY.md` |
| Design System Overview | `docs/ki/DESIGN_SYSTEM_OVERVIEW_RU.md` |
| Agent OS Integration | `docs/guides/AGENT_OS_MVP_INTEGRATION_2026-02-16.md` |
| Definition of Done | `configs/checklists/DEFINITION_OF_DONE.md` |

---

## Agent Session Checklist

At the start of every session:
1. Read `configs/rules/WORKSPACE_STANDARD.md`
2. Run `tree -L 4 .` to map the workspace
3. Identify relevant docs in `docs/ki/` and `docs/adr/`
4. Select working directory using the placement matrix
5. Check `.agent/skills/` for available capabilities

---

## Philosophy

> *We are not writing code to make it work.*
> *We are building systems that scale, read cleanly, and feel inevitable.*

Antigravity is not a sandbox. Antigravity is a **platform**.
