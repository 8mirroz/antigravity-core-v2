# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## System Type

**Antigravity Core** is a multi-agent autonomous development platform — not a single application. It routes tasks (C1–C5 tiers) to optimal models via 44 workflows, maintains BM25+LightRAG semantic memory, and executes via MCP servers.

## Commands

```bash
# System health
python3 repos/packages/agent-os/scripts/swarmctl.py doctor

# Publish active skills to .agent/skills/
python3 repos/packages/agent-os/scripts/swarmctl.py publish-skills

# Run quality gates
bash scripts/run_quality_checks.sh

# Tests (via Makefile, runs through reliability orchestrator)
make test-smoke          # smoke suite
make test-all           # all non-benchmark suites
make test-unit          # unit suite
make test-contract      # contract suite
make test-integration   # integration suite
make test-governance    # governance suite
make test-regression    # regression suite
make test-benchmark    # benchmark suite

# Debug a specific test
make debug-test TEST=<node_name>

# Reliability
make reliability-report    # full reliability report
make reliability-inventory  # inventory of all tests

# LightRAG
make lightrag-test         # run LightRAG tests
make lightrag-build        # build LightRAG
make lightrag-bench        # run benchmarks
```

## Architecture

```
Task → [C1–C5 classification] → [router.yaml] → Workflow/MCP/Model routing
                                                    │
                                        ┌───────────┼────────────┐
                                        ▼           ▼            ▼
                                   MCP Servers  Workflows   Agent Memory
                                   (fs, mem,   (44 types)   (BM25+
                                    search, UI)             LightRAG)
```

**Key configs:**
- `configs/orchestrator/router.yaml` — C1–C5 routing rules, model aliases, fallback chains
- `configs/global/` — connectors, region profiles, quality gates, observability
- `configs/rules/` — workspace standards, tech standards, skills protocol, design DNA, operating policies
- `configs/orchestrator/role_contracts/` — 7 agent roles with explicit responsibilities

**Directory responsibilities:**
- `repos/` — production code (never experimental code)
- `sandbox/` — experimental/prototyping work
- `.agent/skills/` — published skills (activated from `configs/skills/`)
- `.agent/workflows/` — 44 workflow definitions
- `docs/ki/` — 57+ knowledge items, ADRs, guides

## Language Policy

- Code / logs / CLI: **English**
- Reports / communication to owner: **Russian** (with English technical terms accompanied by Russian explanations)

## Claude Code Integration

```bash
# Install Claude templates
bash scripts/install_claude_templates.sh
```

**`.claude/settings.json`** — permissions + hooks:
- Allowed: `Bash(*)`, `Read(**)`, `Write(sandbox/**)`, `Write(repos/**)`, `Write(docs/**)`, `Write(.agent/**)`, `Write(.claude/**)`, `Write(logs/**)`, `Write(scripts/**)`
- Denied: `rm -rf /`, `curl|wget ... | bash`, write to `configs/rules/**`, `configs/orchestrator/router.yaml`, `configs/orchestrator/models.yaml`
- `PostToolUse` hook: runs `scripts/run_quality_checks.sh --quick` after Write/Edit/MultiEdit
- `Stop` hook: runs `scripts/sync_vault.sh` on session end

**`.claude/commands/`** — custom slash commands:
- `/review` — code review against engineering standards + completion gates
- `/swarm` — spawn parallel C4–C5 agent swarm (with independence check + decomposition steps)
- `/pr-review`, `/retro`, `/design-review`, `/fix-github-issue`, `/update-docs`, `/context-prime`

## Critical Rules

- `configs/rules/WORKSPACE_STANDARD.md` — mandatory reading before creating/moving files
- Never modify `configs/rules/*` unless explicitly requested
- Production code lives in `repos/`, never in `sandbox/`
- Skills activation: check `04_SKILLS_PROTOCOL.md` before starting known-domain tasks
- All work must pass applicable DoD gates before claiming DONE (see `06_OPERATING_POLICIES.md`)
