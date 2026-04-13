# 🤖 Antigravity Workspace Operations (L2 Core)

**Status:** Canonical (v2.0)  
**Scope:** Immediate workspace startup and operational logic.  
**Hierarchy:** L2 (Overrides all descriptive L3 standards).

---

## 1. Session Startup Sequence (Mandatory)

At the start of every session, the agent MUST execute these steps before taking any action:

1. **Rule Ingestion:** Read this file and `configs/rules/02_TECH_STANDARDS.md`.
2. **Workspace Discovery:**
   - Execute `list_dir` or `ls -R` (depth 4) to map the territory.
   - Identify active repositories in `repos/`.
   - Identify active experiments in `sandbox/`.
3. **Artifact Mapping:** locate relevant `docs/ki/` or `docs/adr/` related to the task.
4. **Context Loading:** Identify the project root and load the local `README.md` and `package.json` (if applicable).

---

## 2. Decision Engine (Adaptive Routing)

The agent MUST refer to the authoritative routing manifest for all task scaling decisions.

- **Source of Truth:** [router.yaml](file:///Users/user/antigravity-core/configs/orchestrator/router.yaml)
- **Logic:**
  - **T-Type Identification:** (CONFIG, FIX, IMPLEMENT, ARCHITECT, RESEARCH, DESIGN, ASSET_GEN, TELEGRAM).
  - **Complexity Tier:** (C1 Trivial → C5 Critical).
  - **Path Selection:** ⚡ Fast (FREEtier), 🔧 Quality (Coder/Reviewer), 🐝 Swarm (Multi-Agent).

> [!IMPORTANT]
> If `router.yaml` is unavailable, default to **Fast Path** for simple edits and **STOP** for complex architecture.

---

## 3. Storage & Placement Matrix

| Intent | Target Directory |
|---|---|
| Prototyping / New Ideas | `sandbox/<project-slug>/` |
| Feature Development | `repos/<category>/<project-slug>/` |
| Shared Logic / Packages | `repos/packages/<library-name>/` |
| Systems Governance | `configs/` |
| Documentation | `docs/` |

**Forbidden:**
- Writing to workspace root.
- Creating rogue top-level directories.
- Modifying `configs/rules/` without explicit "Evolution" mandate.

---

## 4. File Creation & Modification Rules

1. **Isolation:** Each project is a standalone unit. Never nest Node.js projects.
2. **Source Root:** All source code lives in `/src`.
3. **DoD Compliance:** No task is complete without meeting the [Definition of Done](file:///Users/user/antigravity-core/configs/rules/02_TECH_STANDARDS.md#definition-of-done).
4. **Secrets:** NEVER write hardcoded tokens or keys. Use `.env.example` as a template.

---

## 5. Failure Protocol

- **Error detected:** Stop → Read full trace → Explain root cause → Propose fix.
- **Ambiguity:** If instructions are unclear, **GRILL the user** before acting.
- **Drift:** If the workspace does not match the rules, report the collision immediately.

---

**Last Updated:** 2026-04-13  
**Governance:** Antigravity Principal Auditor
