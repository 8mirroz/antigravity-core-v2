# Exploration Report: Antigravity Core Architectural Debt

**Date**: 2026-04-30
**Explorer**: AI Explorer

---

## 1. Problem & Scope

**Core Question**: What is the current architectural state of Antigravity Core and where are the primary technical debts hindering system stability?

**Exploration Scope**:
- Environment configurations (`.env`, `mcp_config.json`).
- Workflow and rule integrity (`AGENTS.md`, `RULES.md`, `.agent/workflows`).
- Runtime stability (Python environment, `uv`, `ZeraCommandOS`).

---

## 2. Key Insights

1. **Configuration Fragmentation**: Configs are split between local user storage, repo root, and `configs/` directory, creating "visibility debt" for agents.
2. **Environment Fragility (Runtime Debt)**: Hardcoded `PYTHONPATH` in `.env` and missing `python` command confirm critical instability.
3. **Cognitive Rule Load**: A 4-layer navigation structure with 42 active workflows creates a high entry barrier for new agent sessions.
4. **Automation Drift**: Workflows require manual updates across multiple files, leading to inevitable desynchronization.

---

## 3. Detailed Findings

### 3.1 Configuration Fragility
**Exploration Method**: 🔍 Mixed (Search + Code Analysis)

**Findings**:
- `.env` (line 38) hardcodes relative paths in `PYTHONPATH`, breaking imports if scripts are run from subdirectories.
- Conflict between local `mcp_config.json` and repository profiles exists; `mcp_profile_consistency_checker.py` flagged this as a warn/error level drift.

### 3.2 Workflow & Rule Drift
**Exploration Method**: 🔍 Search (Documentation Analysis)

**Findings**:
- Root files (`AGENTS.md`, `RULES.md`) are just redirects.
- 42 workflow files, many model-specific (e.g., `cli-kilo`), indicate over-specialization and maintenance burden.

### 3.3 Runtime Stability
**Exploration Method**: 🧠 Inward (Runtime Analysis)

**Findings**:
- `python` command not found; only `uv` or `python3` works. This blocks standard Makefile commands.
- `ZeraCommandOS` depends on 6+ different YAML registries; any YAML error blocks the entire command system.

---

## 4. Ideas/Solutions List

| Solution | Novelty | Feasibility | Impact | Recommendation |
|----------|:-------:|:-----------:|:------:|:--------------:|
| Unify `PYTHONPATH` via `uv` | ★★ | ★★★ | ★★★ | ⭐ |
| Consolidate workflows (remove CLI-specific) | ★★★ | ★★ | ★★ | 🆗 |
| Auto-validate drift in `pre-commit` | ★ | ★★★ | ★★★ | ⭐ |
| Transition to centralized `AgentRuntime` config | ★★ | ★★ | ★★ | 🆗 |

---

## 5. Action Recommendations

| Priority | Recommendation | Reason |
|:--------:|----------------|--------|
| P0 | Fix `.env` and system Python paths | Necessary for stable `make repo-doctor` and tests. |
| P1 | Sync local `mcp_config` with repo policies | Ensure agents see all available tools. |
| P2 | Audit workflows and remove duplicates | Reduce cognitive load and drift risk. |

---

## 6. Limitations & To-Explore

- Internal logic of `PersonaModeRouter` not explored.
- `swarmctl` behavior without system Python not verified.
- Detailed audit of `router.yaml` for C1-C5 conflicts needed.

---

## 7. References

1. [AGENTS.md](file:///Users/user/antigravity-core/configs/agents/AGENTS.md)
2. [mcp_profile_consistency_checker.py](file:///Users/user/antigravity-core/repos/packages/agent-os/scripts/mcp_profile_consistency_checker.py)
3. [.env](file:///Users/user/antigravity-core/.env)
