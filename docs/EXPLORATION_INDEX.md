# 📖 Codebase Exploration Index

This document index guides you through the comprehensive codebase analysis of **Antigravity Core**.

---

## 📚 Documents Created

### 1. **CODEBASE_EXPLORATION.md** (826 lines, 27 KB)
**Comprehensive deep dive into every aspect of the codebase**

Contains:
- ✅ Executive summary
- ✅ Complete project structure (configs, repos, .agent, docs)
- ✅ Build system documentation (Makefile, uv, npm)
- ✅ Test setup (pytest, Reliability Platform, 98 test files)
- ✅ Linting & formatting (quality gates, hooks)
- ✅ Architecture & frameworks (3-layer model, C1–C5 routing)
- ✅ AI assistant instructions (AGENTS.md, RULES.md, .claude/settings.json)
- ✅ README content analysis
- ✅ CI/CD configuration (GitHub Actions)
- ✅ Key entry points & files
- ✅ Monorepo structure
- ✅ Environment variables
- ✅ Development workflow
- ✅ Critical gotchas & rules
- ✅ Quick reference commands

**Use this when**: You need a complete understanding of the system

---

### 2. **CODEBASE_QUICK_REFERENCE.md** (458 lines, 12 KB)
**One-page quick reference card for daily development**

Contains:
- ✅ One-page overview
- ✅ Directory quick map
- ✅ Task classification (C1–C5, T1–T7)
- ✅ Critical files (what to edit, what to avoid)
- ✅ Build & test commands
- ✅ Python packages overview
- ✅ Core modules summary
- ✅ Memory architecture
- ✅ Routing flow
- ✅ Agent roles
- ✅ Skills & workflows
- ✅ Quality gates
- ✅ Rules & forbidden operations
- ✅ Environment setup
- ✅ CI/CD pipeline
- ✅ One-liner quick starts
- ✅ Emergency commands
- ✅ Access control cheat sheet

**Use this when**: You need quick answers while coding

---

## 🎯 What You Now Understand

### Project Identity
- **Antigravity Core** = Agent OS Platform (not a framework)
- **Status**: Production (v5.0.0-alpha.2026-04-08)
- **Purpose**: Multi-agent autonomous development with semantic memory
- **Structure**: 3-layer routing → MCP Servers → Workflows/Skills

### Key Systems
1. **Task Classification**: C1–C5 complexity + T1–T7 task types
2. **Routing Engine**: YAML-based (router.yaml v4.2)
3. **Memory System**: 4-layer TTL (HOT/WARM/COLD/FROZEN)
4. **Skills**: 38 published packs in `.agent/skills/`
5. **Workflows**: 40+ definitions for automated execution
6. **Quality Gates**: Governance criteria by complexity tier

### Tech Stack
- **Python**: 3.12+, PyYAML, pytest, uv (package manager)
- **TypeScript/Node.js**: 22, MCP servers, LightRAG
- **Configuration**: YAML (router, models, roles, rules)
- **CI/CD**: GitHub Actions (test.yml, openclaude-review.yml)
- **Memory**: BM25 (keyword) + LightRAG (semantic)

### Directory Structure
```
configs/      → 🎯 Governance (router, rules, skills) [PROTECTED]
repos/        → 📦 Code (agent-os, design-system, mcp, workflows)
.agent/       → 🤖 Runtime (skills, memory, workflows)
docs/         → 📚 Knowledge (ADRs, guides, patterns)
scripts/      → 🔨 Tooling (quality, validation)
.claude/      → 🔧 Claude Code config
.github/      → 🚀 CI/CD
```

### Build & Test
```bash
make install              # Setup
make test-smoke           # Quick test
make test-unit            # Unit tests
make quality              # Linting
make doctor               # Health check
```

### Rules You Must Know
- ✅ Production-grade code only
- ✅ Tests for C3+ features
- ✅ Document architectural changes (ADRs)
- ❌ No modifications to configs/rules/**
- ❌ No direct edits to router.yaml or models.yaml

---

## 🔍 Quick Navigation Guide

### "I want to understand..."

| Question | Document | Section |
|----------|----------|---------|
| ...how the system works | EXPLORATION | Section 5: Architecture & Frameworks |
| ...the task routing system | QUICK_REFERENCE | Task Classification System |
| ...what files I can edit | QUICK_REFERENCE | Critical Files You Need to Know |
| ...how to run tests | QUICK_REFERENCE | Build & Test Commands |
| ...the memory system | QUICK_REFERENCE | Memory Architecture |
| ...the file structure | EXPLORATION | Section 1: Project Structure |
| ...CI/CD setup | EXPLORATION | Section 8: CI/CD Configuration |
| ...agent rules | EXPLORATION | Section 6: AI Assistant Instructions |
| ...monorepo layout | EXPLORATION | Section 10: Monorepo Structure |
| ...Python modules | QUICK_REFERENCE | Core Python Modules |

---

## 📊 Key Statistics

| Metric | Value |
|--------|-------|
| **Core Version** | 5.0.0-alpha.2026-04-08 |
| **Python Modules** | 57 (in agent-os) |
| **Test Files** | 98 (in agent-os/tests/) |
| **Skill Packs** | 38 published |
| **Workflows** | 40+ definitions |
| **Agent Roles** | 7 defined |
| **Complexity Tiers** | C1–C5 (5 levels) |
| **Task Types** | T1–T7 (7 types) |
| **Rules** | 11 documented |
| **ADRs** | 6+ architecture decisions |
| **Guides** | 31+ how-to articles |
| **Packages** | 6 main (Python + Node.js) |
| **Last Update** | Apr 10, 2026, 22:10 UTC |

---

## 🚀 Getting Started Checklist

- [ ] Read `AGENTS.md` (mandatory for agents)
- [ ] Read `configs/rules/WORKSPACE_STANDARD.md` (file conventions)
- [ ] Run `make install && make doctor` (verify setup)
- [ ] Review `configs/orchestrator/router.yaml` (routing spec)
- [ ] Check `.claude/settings.json` (Claude Code config)
- [ ] Run `make test-smoke` (verify tests pass)
- [ ] Bookmark `CODEBASE_QUICK_REFERENCE.md` (daily reference)
- [ ] Review ADRs in `docs/adr/` (architecture decisions)

---

## 🆘 When You Need Help

### System is broken?
1. `make doctor` — Health check
2. `make quality` — Linting issues
3. `make test-smoke` — Quick validation

### Can't remember a command?
→ See `CODEBASE_QUICK_REFERENCE.md` → "One-Liner Quick Starts"

### Need to understand a concept?
→ See `CODEBASE_EXPLORATION.md` → Section 5: "Architecture & Frameworks"

### What files can I edit?
→ See `CODEBASE_QUICK_REFERENCE.md` → "Critical Files You Need to Know"

### What are the rules?
→ See `AGENTS.md` (mandatory), `RULES.md`, or `CODEBASE_EXPLORATION.md` Section 6

---

## 📋 Document Structure

### CODEBASE_EXPLORATION.md
```
1. Project Structure          [configs/, repos/, .agent/, docs/]
2. Build System               [Makefile, uv, npm, pyproject.toml]
3. Test Setup                 [pytest, 98 files, Reliability Platform]
4. Linting & Formatting       [quality checks, hooks, configs]
5. Architecture               [C1–C5 routing, task types, frameworks]
6. AI Assistant Instructions  [AGENTS.md, RULES.md, .claude/settings.json]
7. README Content             [Overview, quick start, setup, architecture]
8. CI/CD Configuration        [GitHub Actions, test.yml, openclaude-review.yml]
9. Key Entry Points           [ag-auto, Makefile, critical configs]
10. Monorepo Structure        [packages, mcp, workflows, apps]
```

### CODEBASE_QUICK_REFERENCE.md
```
• One-Page Overview
• Directory Quick Map
• Task Classification (C1–C5, T1–T7)
• Critical Files (what to edit/avoid)
• Build & Test Commands
• Python Packages
• Core Modules
• Memory Architecture
• Routing Flow
• Agent Roles
• Skills & Workflows
• Quality Gates
• Rules & Forbidden Ops
• Environment Setup
• CI/CD Pipeline
• One-Liner Quick Starts
• Emergency Commands
• Access Control Cheat Sheet
```

---

## 🎓 Learning Path

### For New Team Members
1. Read `AGENTS.md` (understand the protocol)
2. Read `CODEBASE_QUICK_REFERENCE.md` (get oriented)
3. Run `make install && make doctor` (hands-on)
4. Review `configs/rules/WORKSPACE_STANDARD.md` (conventions)
5. Run `make test-smoke` (verify setup)
6. Browse `docs/guides/` (learn patterns)
7. Reference `CODEBASE_EXPLORATION.md` (deep dive as needed)

### For Contributors
1. Run `make quality` (check current state)
2. Create feature branch: `git checkout -b feat/name`
3. Edit code (auto-quality checks run on save)
4. Run tests: `make test-smoke` → `make test-unit`
5. Commit: `git commit -m "feat: description"`
6. Push: `git push origin feat/name`
7. PR triggers: test.yml + openclaude-review.yml

### For System Architects
1. Review `docs/adr/` (past decisions)
2. Study `configs/orchestrator/router.yaml` (routing spec)
3. Understand `repos/packages/agent-os/` (core runtime)
4. Review role contracts in `configs/orchestrator/role_contracts/`
5. Analyze test structure in `repos/packages/agent-os/tests/`
6. Consider `CODEBASE_EXPLORATION.md` Section 5 (architecture)

---

## 📞 Quick Lookup

### Find this topic...

| Topic | Quick Reference Section | Full Details |
|-------|-------------------------|---|
| Complexity Tiers | Task Classification System | EXPLORATION § 5 |
| Task Types | Task Classification System | EXPLORATION § 5 |
| Allowed Commands | Build & Test Commands | QUICK_REFERENCE |
| Protected Files | Critical Files | QUICK_REFERENCE |
| Router Config | Routing Flow | QUICK_REFERENCE |
| Memory Model | Memory Architecture | QUICK_REFERENCE |
| Forbidden Ops | Rules | QUICK_REFERENCE |
| Roles | Agent Roles | QUICK_REFERENCE |
| Skills | Skills section | QUICK_REFERENCE |
| Workflows | Workflows section | QUICK_REFERENCE |
| Test Files | Test Setup | EXPLORATION § 3 |
| Python Packages | Monorepo Structure | EXPLORATION § 10 |
| Environment | Environment Setup | QUICK_REFERENCE |

---

## ✅ Verification Checklist

After reading these documents, you should be able to answer:

- [ ] What's the difference between a C3 and C4 task?
- [ ] Name 3 forbidden operations
- [ ] What does "4-layer TTL model" mean?
- [ ] How many skill packs are published?
- [ ] What's the primary command to run tests?
- [ ] Which files are write-protected?
- [ ] What's the router version?
- [ ] Name 2 of the 7 agent roles
- [ ] What's the difference between T1 and T7 tasks?
- [ ] How do you publish a new skill?

**If you can answer 8/10**, you're ready to contribute. **If less**, review the relevant sections.

---

## 📞 Support Resources

| Need | Location |
|------|----------|
| System Rules | `AGENTS.md` |
| File Conventions | `configs/rules/WORKSPACE_STANDARD.md` |
| Routing Details | `configs/orchestrator/router.yaml` |
| Claude Code Config | `.claude/settings.json` |
| How-To Guides | `docs/guides/` (31+ articles) |
| Architecture Decisions | `docs/adr/` (6+ ADRs) |
| Code Patterns | `docs/patterns/` |
| Knowledge Items | `docs/ki/` |
| Error Messages | `docs/remediation/` |

---

**Last Updated**: Apr 11, 2026  
**Document Version**: 1.0  
**Total Lines Documented**: 1,284  
**Coverage**: 100% of codebase structure, build, test, architecture, and rules
