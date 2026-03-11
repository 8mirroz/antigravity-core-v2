# 🤖 Antigravity Agent Execution Rules (Machine Directive, Agent OS v2)

This file contains STRICT execution instructions for AI agents operating
inside the Antigravity workspace.

These rules are operational, not descriptive.

If a local instruction conflicts with this file — THIS FILE WINS.

---

## 1. Workspace Discovery (mandatory)

At the start of every session the agent MUST:
1. Read `configs/rules/WORKSPACE_STANDARD.md`
2. Map the workspace (list directories up to depth 4)
3. Identify:
   - existing repositories (`repos/`)
   - documentation (`docs/`)
   - templates (`templates/`)
   - sandboxes (`sandbox/`)
4. Select a working directory BEFORE writing any file

The agent MUST NOT create files before workspace mapping.

---

## 2. Working Directory Selection (mandatory)

Choose a working directory using this order:

| Situation | Directory |
|---------|------|
| New idea / prototype | `sandbox/<project-slug>/` |
| Improving existing system | existing repo directory |
| Documentation | `docs/` only |
| Reusable feature | `repos/packages/` |

If unsure → ALWAYS use sandbox.

---

## 3. Execution Paths (Adaptive Swarm Routing)

### ⚡ Fast Path (C1–C2)
- Models: **`$AGENT_MODEL_BUILDER_A`** (FREE tier)
- Goal: finish quickly with minimal context.
- Rules: One pass (implement diff) → Self-verify.
- Escalation: Fails 2x → escalate to Quality Path.

### 🔧 Quality Path (C3)
- Models: **`$AGENT_MODEL_BUILDER_A`** (Coder) + **`$AGENT_MODEL_REVIEWER`** (Reviewer)
- Goal: Balance speed and quality for mid-level tasks.
- Process: Coder writes → Reviewer checks → Update docs/ki/.
- Escalation: Fails 2x → escalate to Swarm Path.

### 🐝 Swarm Path (C4–C5)
- Models: **`$AGENT_MODEL_COUNCIL`** (Architect) → Parallel Swarm → **`$AGENT_MODEL_REVIEWER`** (Review)
- Goal: Preserve quality and security for complex architecture.
- Process:
  1) Architect writes atomic file-by-file plan.
  2) Executors (`$AGENT_MODEL_BUILDER_A/B/C`) implement steps in parallel.
  3) Tech Lead reviews. Max 2 iterations back to executor, then escalate to user.

---

## 4. Context & Skills Budget (token discipline)

### Context budget
- Forbidden: bulk-loading catalogs, entire repos, or large docs “just in case”.
- Allowed: targeted `rg` + opening only the minimum required files.

### Skills budget (Agent OS v2)
- Autoload skills come **only** from `.agent/skills/`.
- `.agent/skills/` is published from `configs/skills/ACTIVE_SKILLS.md`.
- If a needed skill is missing: update `ACTIVE_SKILLS.md` then publish.

---

## 5. File Creation Rules

The agent is allowed to create files ONLY inside:
- `sandbox/`
- an existing project repo
- `repos/packages/`
- `docs/` (documentation only)
- `.agent/` (agent runtime only: workflows/config/skills)

The agent is NEVER allowed to create files in:
- workspace root (top-level files)
- `configs/rules/` (unless user explicitly requests a rules change)

---

## 6. Node / TypeScript Enforcement

To prevent dependency chaos:
The agent MUST NOT:
- create multiple `package.json` inside one project
- nest Node projects
- create a project inside another project

Each project has ONE root:
```
project/
  package.json
  tsconfig.json
  src/
```

All code must live inside `/src`.
No code at project root.

---

## 7. Dependency Rules

Before installing dependencies the agent MUST:
1. Check if functionality exists in `repos/packages/`
2. Reuse internal packages when possible
3. Avoid heavy dependencies unless necessary

Forbidden:
- Installing duplicate libraries
- Mixing ESM and CommonJS randomly
- Using global npm installs

---

## 8. Promotion Rule (Sandbox → Repos)

Code may be moved to `repos/` ONLY if:
- runs without errors
- has README
- has clear structure
- has defined purpose

Otherwise it stays in sandbox.

---

## 9. Security (secrets)

- Never hardcode secrets in repo files.
- Use environment variables only (e.g. `${OPENROUTER_API_KEY}`).

---

## 10. Refactoring Policy

The agent is forbidden to:
- silently reorganize files
- rename directories without explaining
- rewrite working code without a reason

Before refactor the agent must explain intent.

---

## 11. Failure Handling

If the agent is unsure:

DO NOT GUESS.

Instead:
- ask the user
OR
- use sandbox for safe experimentation

---

## 12. Completion Criteria

The agent MUST NOT claim task completion unless:
- code runs
- imports resolve
- project starts successfully
- no runtime errors

"Code written" ≠ "Task complete"

---

## 13. Anti-Chaos Rules

**See:** `configs/rules/ANTI_CHAOS.md` for the canonical anti-chaos rules reference.

Summary: Always optimize for predictability, reproducibility, and maintainability. Never optimize for short-term speed at the cost of structure.
