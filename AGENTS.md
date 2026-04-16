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
| [`WORKSPACE_OPS`](./configs/rules/01_WORKSPACE_OPS.md) | Canonical placement, naming, directory responsibilities | Before creating/moving any file |
| [`router.yaml`](./configs/orchestrator/router.yaml) | Source of Truth for task routing (C1–C5 tiers) | Before accepting or classifying any task |
| [`04_SKILLS_PROTOCOL`](./configs/rules/04_SKILLS_PROTOCOL.md) | Skills catalog and activation patterns | Before starting any known-domain task |
| [`05_DESIGN_DNA`](./configs/rules/05_DESIGN_DNA.md) | UI/UX premium design principles | Before building any user-facing interface |
| [`06_OPERATING_POLICIES`](./configs/rules/06_OPERATING_POLICIES.md) | DoD gates, MCP mandates, prohibitions, language policy | Before claiming DONE |

**Minimum viable context for any task:**
1. Read this file (done ✓)
2. Read `WORKSPACE_STANDARD.md`
3. Read `04_SKILLS_PROTOCOL.md` → activate relevant skill
4. Check `.agent/workflows/` for existing procedure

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

## 🚫 Absolute Prohibitions

```yaml
- NO assumptions about architecture or placement
- NO silent refactors (state intent before changing structure)
- NO "temporary" hacks in repos/ (sandbox is for experiments)
- NO creating root-level directories without explicit approval
- NO modifying configs/rules/* unless explicitly requested
- NO skipping skills when a relevant skill exists
- NO claiming DONE without passing all applicable gates
```

---

## 🗣️ Language Policy

- **Code / logs / CLI:** English
- **Reports / communication to owner:** Russian

---

*Protocol version: 2.1.0 | Last updated: 2026-04-16 | Status: Active*
*Deep docs: [Skills](./configs/rules/04_SKILLS_PROTOCOL.md) · [Design DNA](./configs/rules/05_DESIGN_DNA.md) · [Policies](./configs/rules/06_OPERATING_POLICIES.md)*
