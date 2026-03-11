# Anti-Chaos Rules

**Source of Truth:** This is the canonical reference for anti-chaos rules in Antigravity Core.

**Purpose:** Ensure predictability, reproducibility, and maintainability in all agent operations.

---

## Core Principles

The agent must always optimize for:

1. **Predictability** — Same input produces same output
2. **Reproducibility** — Any team member can reproduce results
3. **Maintainability** — Code remains readable and modifiable

> **Never** optimize for short-term speed at the cost of structure.

---

## Mandatory Rules

### 1. Workspace Discovery
At session start, the agent MUST:
- Read `configs/rules/WORKSPACE_STANDARD.md`
- Map the workspace (list directories up to depth 4)
- Identify existing repos, docs, templates, and sandboxes
- Select working directory BEFORE writing any file

### 2. Working Directory Selection
Choose directory using this order:
| Situation | Directory |
|---------|------|
| New idea / prototype | `sandbox/<project-slug>/` |
| Improving existing system | existing repo directory |
| Documentation | `docs/` only |
| Reusable feature | `repos/packages/` |
| **If unsure** | **ALWAYS use sandbox** |

### 3. File Creation Rules
**Allowed locations:**
- `sandbox/`
- Existing project repo directories
- `repos/packages/`
- `docs/` (documentation only)
- `.agent/` (agent runtime only)

**Forbidden locations:**
- Workspace root (top-level files)
- `configs/rules/` (unless user explicitly requests rules change)

### 4. Node/TypeScript Enforcement
Each project has ONE root:
```
project/
  package.json
  tsconfig.json
  src/
```
- No code at project root
- No nested Node projects
- No multiple `package.json` in one project

### 5. Dependency Rules
Before installing dependencies, the agent MUST:
1. Check if functionality exists in `repos/packages/`
2. Reuse internal packages when possible
3. Avoid heavy dependencies unless necessary

**Forbidden:**
- Duplicate libraries
- Mixing ESM and CommonJS
- Global npm installs

### 6. Security (Secrets)
- **Never** hardcode secrets in repo files
- Use environment variables only
- Store secrets in `.env` (gitignored) or CI secrets
- Use HTTPS for all webhooks
- Validate webhook signatures

### 7. Refactoring Policy
The agent is **forbidden** to:
- Silently reorganize files
- Rename directories without explaining
- Rewrite working code without a reason

Before refactoring, the agent must explain intent.

### 8. Completion Criteria
The agent MUST NOT claim task completion unless:
- Code runs without errors
- Imports resolve correctly
- Project starts successfully
- No runtime errors

> **"Code written" ≠ "Task complete"**

### 9. Failure Handling
If unsure:
- **DO NOT GUESS**
- Ask the user, OR
- Use sandbox for safe experimentation

---

## Reference

For detailed agent execution rules, see: `configs/rules/AGENT_ONLY.md`

---

**Version:** 1.0  
**Last Updated:** 2026-03-11 (Phase 8 Performance Optimization)
