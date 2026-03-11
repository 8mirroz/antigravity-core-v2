# 🌌 Antigravity Workspace Standard (Authoritative)

> **Status:** Canonical  
> **Scope:** Global workspace rules  
> **Applies to:** All AI agents, tools, and contributors  
> **Priority:** Highest (overrides local instructions unless explicitly stated)

---

## 🎯 Purpose

This document defines the **non-negotiable standards** for the Antigravity Core workspace.
Its goal is to eliminate chaos, enforce architectural clarity, and ensure all work is
**production-grade, scalable, and premium by default**.

This is not a suggestion.  
This is the **source of truth**.

---

## 🏗️ Workspace Directory Structure

The workspace root MUST contain only the following directories:

antigravity-core/
├── configs/
├── docs/
├── repos/
├── sandbox/
└── templates/


### 🚫 Forbidden
- Creating new top-level directories without explicit user approval
- Renaming or deleting existing top-level directories
- Modifying files inside `configs/rules/` unless explicitly requested

---

## 📦 Directory Responsibilities

### `configs/`
Global configuration and governance.

configs/
├── rules/ # Authoritative workspace & agent rules
├── checklists/ # QA, release, deployment checklists
└── tooling/ # Lint, format, shared tool configs


---

### `docs/`
Human-readable knowledge and system memory.

docs/
├── ki/ # Knowledge Items (how things work, system rules)
├── adr/ # Architecture Decision Records
├── guides/ # How-tos and usage guides
├── references/ # External links, specs, research
└── patterns/ # Reusable code patterns from Ralph's Loop


Rules:
- Any new system behavior MUST be documented in `docs/ki/`
- Any architectural decision MUST have an ADR entry

---

### `repos/`
Production-ready, reusable, versionable systems.

repos/
├── apps/ # Web apps (Next.js, dashboards, sites)
├── telegram/ # Telegram bots & mini apps
├── data/ # Scraping, parsing, research tooling
├── mcp/ # Model Context Protocol servers
├── packages/ # Shared libraries and utilities
├── skills/ # Custom capability folders (instructions, scripts, resources)
└── workflows/ # Automated step-by-step procedures for complex tasks


❗ Code is moved here **only after validation**.

---

### `sandbox/`
Experimental and validation space.

Rules:
- ALL new work starts here
- Rapid prototyping is encouraged
- Broken, experimental, or incomplete code is allowed
- Once validated → move to `repos/`

---

### `templates/`
Boilerplates and starter kits.

Examples:
- Next.js app template
- Telegram bot template
- Scraper template

Templates MUST be clean, minimal, and opinionated.

---

## 🧭 Naming & Placement Rules

### Project Slug Format
lowercase-kebab-case


Examples:
- `telegram-mini-shop`
- `proxy-scraper-lab`
- `nextjs-landing-kotora`

---

### Placement Matrix

| Project Type            | Location                         |
|-------------------------|----------------------------------|
| Web apps / sites        | `repos/apps/<name>/`             |
| Telegram bots / miniapp | `repos/telegram/<name>/`         |
| Scraping / parsing      | `repos/data/<name>/`             |
| MCP servers             | `repos/mcp/<server-name>/`       |
| Shared libs / tools     | `repos/packages/<name>/`         |

---

## 🎨 Antigravity Design DNA

All user-facing products MUST follow these principles:

1. **Premium First**
   - No generic UI
   - No default styles
   - No placeholder visuals

2. **Modern Aesthetics**
   - Dark mode by default
   - Glassmorphism, depth, gradients
   - Smooth micro-interactions

3. **Typography Discipline**
   - Inter / Outfit / Roboto preferred
   - Clear hierarchy
   - High legibility

4. **Motion & Feedback**
   - Subtle animations
   - Meaningful hover & state transitions

---

## 💻 Engineering Standards

### General
- Clarity over cleverness
- Modular, composable architecture
- Explicit naming (no magic)
- Type safety is mandatory

### Frontend
- TypeScript-first
- Tailwind or Vanilla CSS
- Responsive & accessible (WCAG baseline)
- Dark mode supported

### Backend / Logic
- Explicit error handling
- No silent failures
- Structured logging
- Performance-aware design

---

## 🔄 Standard Workflow

1. **Research First**
   - Read relevant `docs/ki/`
   - Check existing repos for similar logic

2. **Prototype**
   - Build in `sandbox/<project-slug>/`

3. **Validate**
   - Ensure happy-path works
   - Handle failures explicitly

4. **Promote**
   - Move stable code to `repos/`
   - Add documentation

---

## ✅ Definition of Done (DoD)

A task or project is considered **DONE** only if:

- `README.md` exists with:
  - purpose
  - install steps
  - run instructions
- `.env.example` exists (if env vars are used)
- Code passes lint/format
- Errors are handled with meaningful messages
- A minimal happy-path test or script exists
- Relevant docs updated (`docs/ki/` or `docs/adr/`)

If any item is missing → **NOT DONE**.

---

## 🤖 AI Agent Mandatory Rules

These rules override all local context unless explicitly waived.

### Before Any Action
- Read this file fully
- Run `tree -L 4 .` to understand the workspace
- Identify relevant docs before writing code

### While Working
- NEVER create new root-level directories
- NEVER move files without stating intent first
- NEVER guess architecture or placement
- DEFAULT to `sandbox/` if unsure

### Before Claiming Completion
- Verify Definition of Done
- Confirm correct placement
- Confirm documentation updates

---

## 🛑 Absolute Prohibitions

- No assumptions
- No silent refactors
- No undocumented behavior
- No “temporary” hacks in `repos/`

---

## 🧠 Philosophy

> *We are not writing code to make it work.*  
> *We are building systems that scale, read cleanly, and feel inevitable.*

Antigravity is not a sandbox.
Antigravity is a **platform**.