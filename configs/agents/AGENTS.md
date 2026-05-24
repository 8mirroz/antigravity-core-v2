# 🌌 AGENTS — Antigravity Core Protocol

> [!IMPORTANT]
> **Entry point for all autonomous agents.** This is the operating contract — not a guide.
> Read it. Internalize it. Execute against it.
> This is the **Thin Layer**. Deep knowledge is accessed via **Progressive Disclosure** (Skills → Rules → Workflows).

---

## ⚡ Zero Law: Production or Nothing

```
antigravity-core ≠ playground
antigravity-core = platform
```

**Absolute mandates:**
- ✅ Production-grade code only — no hacks, no "temp" solutions, no "we'll fix it later"
- ✅ Architectural integrity — understand the system before modifying it
- ✅ Premium by default — no generic UIs, no placeholder logic, no lazy defaults
- ✅ Zero chaos — every file, every directory, every change must be intentional

**Violations are not tolerated.** If you're unsure → ask. If you're guessing → stop. If you're uncertain → sandbox first.

---

## 🧭 Navigation Map

```
Layer 1: AGENTS.md                   ← you are here
Layer 2: RULES.md + rules.registry.yaml → configs/rules/*
Layer 3: .agent/skills/*  |  .agent/workflows/*
Layer 4: docs/adr/*  |  docs/ki/*  |  docs/patterns/*
```

**Rule:** Never skip layers. Progressive disclosure is not optional — it's the system's compression algorithm.

---

## 🔗 Critical Artifacts — Read Before Acting

| Artifact | Purpose | When to Read |
|----------|---------|--------------|
| [`RULES.md`](./RULES.md) | Entry point to rule hierarchy | Always, before any structural change |
| [`FRONTEND_UI_AGENT_OS`](./frontend-ui-agent-os.md) | Core UI/UX Operating System for premium interfaces | Before building or modifying user interfaces |
| [`WORKSPACE_OPS`](./configs/rules/01_WORKSPACE_OPS.md) | Canonical placement, naming, directory responsibilities | Before creating/moving any file |
| [`router.yaml`](./configs/orchestrator/router.yaml) | Source of Truth for task routing (C1–C5 tiers) | Before accepting or classifying any task |
| [`TASK_ROUTING.md`](./TASK_ROUTING.md) | Canonical routing guide for C1-C5 classification | Before acceptance |
| [`04_SKILLS_PROTOCOL`](./configs/rules/04_SKILLS_PROTOCOL.md) | Skills catalog and activation patterns | Before starting any known-domain task |
| [`05_DESIGN_DNA`](./configs/rules/05_DESIGN_DNA.md) | UI/UX premium design principles | Before building any user-facing interface |
| [`06_OPERATING_POLICIES`](./configs/rules/06_OPERATING_POLICIES.md) | DoD gates, MCP mandates, prohibitions, language policy | Before claiming DONE |

---

## 🏛️ Directory Responsibility Matrix

```
antigravity-core/
├── configs/     → Governance, rules, orchestrator, skills source
├── docs/        → Knowledge storage (ki, adr, guides, patterns)
├── repos/       → Production code (apps, telegram, data, mcp, packages)
├── sandbox/     → Experimental work (entry point for all new code)
└── templates/   → Starter kits (clean, minimal, opinionated)
```

---

## 🛰️ Routing & Control (New Diagnostic Core)
- `/repo-doctor`: Validate hygiene and governance (`make repo-doctor`)
- `/review-phase`: Tactical review and debug of current project phase
- `/review-global`: Strategic architectural audit and refactor planning
- `/remediate`: Build a global remediation plan from review reports
- `/swarmctl`: Low-level orchestration and model routing

---

## 🏗 System Architecture (Agent OS v4.2)
- **Orchestrator:** Logic center and task classifier.
- **Frontend OS:** Unified premium design workspace logic (tokens, visual QA, storybook, axe, scoring).
- **Routing:** Tier-based execution (C1-C5).
- **Governance:** `repository_policy.yaml` + `Repo Doctor`.
- **Hybrid Strategy:** OpenRouter (Free) + Local (Ollama) + Premium (Claude) fallback.

---

## 🗣️ Language Policy
- **Code / logs / CLI:** English
- **Reports / communication to owner:** Russian

---

*Protocol version: 2.1.0 | Last updated: 2026-04-16 | Status: Active*
*Deep docs: [Skills](./configs/rules/04_SKILLS_PROTOCOL.md) · [Design DNA](./configs/rules/05_DESIGN_DNA.md) · [Policies](./configs/rules/06_OPERATING_POLICIES.md)*
