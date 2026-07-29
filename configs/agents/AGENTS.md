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

## 📍 Current Status

- **Latest Arch Version:** `genesis/v1` (Docs-as-Code & Architecture Control Plane)
- **Active Task List:** `Phase 0, Phase 1 & Phase 2 Complete ✅`
- **Last Updated:** `2026-05-28`

---

## 🧭 Navigation Map

```
Layer 1: AGENTS.md                   ← you are here
Layer 2: RULES.md + rules.registry.yaml → configs/rules/*
Layer 3: .agent/skills/*  |  .agent/workflows/*
Layer 4: docs/adr/*  |  docs/ki/*  |  docs/patterns/*  |  genesis/v1/*
```

**Rule:** Never skip layers. Progressive disclosure is not optional — it's the system's compression algorithm.

---

## 🔗 Critical Artifacts — Read Before Acting

| Artifact | Purpose | When to Read |
|----------|---------|--------------|
| [`RULES.md`](../../RULES.md) | Entry point to rule hierarchy | Always, before any structural change |
| [`AGENT_ONBOARDING`](../../docs/AGENT_ONBOARDING.md) | Complete agent system overview & boot sequence | Upon starting any new session or workspace |
| [`DEFINITION_OF_DONE`](../../docs/checklists/DEFINITION_OF_DONE.md) | Quality gates, test mandates, and completion criteria | Before claiming any task DONE |
| [`WORKSPACE_OPS`](../rules/01_WORKSPACE_OPS.md) | Canonical placement, naming, directory responsibilities | Before creating/moving any file |
| [`router.yaml`](../orchestrator/router.yaml) | Source of Truth for task routing (C1–C5 tiers) | Before accepting or classifying any task |
| [`AGENT_OS_RUNTIME.md`](./AGENT_OS_RUNTIME.md) | Technical spec for Agent-OS runtime (C1–C5, contracts, leases, quality gates, observability) | Before parent-child swarm orchestration or runtime debugging |
| [`04_SKILLS_PROTOCOL`](../rules/04_SKILLS_PROTOCOL.md) | Skills catalog and activation patterns | Before starting any known-domain task |
| [`05_DESIGN_DNA`](../rules/05_DESIGN_DNA.md) | UI/UX premium design principles | Before building any user-facing interface |
| [`06_OPERATING_POLICIES`](../rules/06_OPERATING_POLICIES.md) | DoD gates, MCP mandates, prohibitions, language policy | Before claiming DONE |
| [`07_UI_SUPPLY_CHAIN`](../rules/07_UI_SUPPLY_CHAIN.md) | Provenance, component approval and UI research boundary | Before UI research or component import |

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

## 🚀 Agent Skills Lifecycle Commands (Addy Osmani)
The system has been extended with the `agent-skills` package. You can trigger the following commands to enforce senior engineering workflows:
- `/spec`: Define what to build (spec before code). Triggers [spec-driven-development](file:///Users/user/antigravity-core/configs/skills/agent-skills/spec-driven-development).
- `/plan`: Plan how to build it (small, atomic tasks). Triggers [planning-and-task-breakdown](file:///Users/user/antigravity-core/configs/skills/agent-skills/planning-and-task-breakdown).
- `/build`: Build incrementally (one slice at a time). Triggers [incremental-implementation](file:///Users/user/antigravity-core/configs/skills/agent-skills/incremental-implementation).
- `/test`: Prove it works. Triggers [test-driven-development](file:///Users/user/antigravity-core/configs/skills/agent-skills/test-driven-development).
- `/review`: Review before merge. Triggers [code-review-and-quality](file:///Users/user/antigravity-core/configs/skills/agent-skills/code-review-and-quality).
- `/webperf`: Audit web performance. Triggers [performance-optimization](file:///Users/user/antigravity-core/configs/skills/agent-skills/performance-optimization).
- `/code-simplify`: Simplify the code. Triggers [code-simplification](file:///Users/user/antigravity-core/configs/skills/agent-skills/code-simplification).
- `/ship`: Ship to production safely. Triggers [shipping-and-launch](file:///Users/user/antigravity-core/configs/skills/agent-skills/shipping-and-launch).

Use `using-agent-skills` as the meta-routing entrypoint.

## 🎞️ Lottie / dotLottie

Follow [AGENTS.lottie.md](./AGENTS.lottie.md) for Lottie and dotLottie work.
Load `configs/skills/lottie-pipeline/SKILL.md` before changing animation
assets or player integrations.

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

*Protocol version: 2.1.0 | Last updated: 2026-05-28 | Status: Active*
*Deep docs: [Skills](../rules/04_SKILLS_PROTOCOL.md) · [Design DNA](../rules/05_DESIGN_DNA.md) · [Policies](../rules/06_OPERATING_POLICIES.md)*
