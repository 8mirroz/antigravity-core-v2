# Exploration Report: agent-os v4 Alignment

**Date**: 2026-02-24
**Explorer**: AI Explorer

---

## 1. Problem & Scope

**Core Question**: Is the `agent-os` package architecturally aligned with the new Antigravity v4 configuration engine, and what legacy "traps" remain?

**Exploration Scope**:
- Included: `repos/packages/agent-os/src/agent_os/model_router.py`, `scripts/routing_consistency_checker.py`, `src/agent_os/contracts.py`.
- Excluded: External cloud memory store implementations.

---

## 2. Key Insights

1. **[Config Source Drift]**: `ModelRouter` in `agent-os` is significantly out of sync with v4 standards. It still looks for `configs/tooling/model_routing.json` and `.agent/config/model_router.yaml` (Legacy) as primary sources, ignoring the new `configs/orchestrator/router.yaml`.
2. **[Logic Redundancy]**: The package contains its own `parse_simple_yaml` implementation, which is redundant now that the system is moving towards a unified Context MCP for configuration retrieval.
3. **[Dynamic Model Resolution]**: While no hardcoded model names (DeepSeek/Gemini) were found in the Python source (grep: no results), the logic relies on JSON/YAML structures that are now considered secondary or deprecated.
4. **[Contract Stability]**: `ModelRouteInput` and `ModelRouteOutput` contracts appear stable but don't yet account for "Role-based" routing introduced in v4 planning.

---

## 3. Detailed Findings

### 3.1 Model Routing Logic
**Exploration Method**: 🔍 Search / 🧠 Diverge

**Findings**:
- `ModelRouter.__init__` (line 107-109) hardcodes paths to `model_routing.json` and `model_providers.json`.
- `_lookup_model_tier` explicitly searches the `routing` array in the JSON file.
- `route()` method implements a "hybrid" vs "legacy" mode (line 210), but neither mode understands the v4 Orchestrator tiering logic fully.

**Source**: [model_router.py](file:///Users/user/antigravity-core/repos/packages/agent-os/src/agent_os/model_router.py)

### 3.2 Consistency Checking
**Exploration Method**: 🔍 Search

**Findings**:
- `routing_consistency_checker.py` validates `model_routing.json` against `model_providers.json`. 
- It emits warnings if `.agent/config/model_router.yaml` strategy is `free-first` while providers use `hybrid`.
- **Trap**: This script will report "OK" even if the system is completely missing the v4 `router.yaml` definition, as it doesn't check the orchestrator configs.

**Source**: [routing_consistency_checker.py](file:///Users/user/antigravity-core/repos/packages/agent-os/scripts/routing_consistency_checker.py)

---

## 4. Ideas/Solutions List

| Solution | Novelty | Feasibility | Impact | Recommendation |
|----------|:-------:|:-----------:|:------:|:--------------:|
| **MCP-Native Router** | ★★★ | ★★★ | ★★★ | ⭐ |
| **Config Loader Refactor** | ★★ | ★★★ | ★★ | ✔️ |
| **Legacy Pruning** | ★ | ★★★ | ★★ | ✔️ |

---

## 5. Action Recommendations

| Priority | Recommendation | Reason |
|:--------:|----------------|--------|
| P0 | Refactor `ModelRouter` to use `mcp-antigravity-context` | Eliminate source drift and redundancy. |
| P1 | Update `routing_consistency_checker.py` | Ensure v4 `router.yaml` and `models.yaml` are the new ground truth. |
| P2 | Remove `parse_simple_yaml` from Python | Reduce surface area and use more robust parsing (e.g., `PyYAML` or MCP). |

---

## 6. Limitations & To-Explore

- **Integration Tests**: Need to verify if `swarmctl.py` or other CLI tools in `agent-os` bypass the router and call models directly.
- **MCP Latency**: The impact of moving from local JSON read to MCP tool call for every route request needs benchmarking.

---

## 7. References
1. [model_router.py](file:///Users/user/antigravity-core/repos/packages/agent-os/src/agent_os/model_router.py)
2. [routing_consistency_checker.py](file:///Users/user/antigravity-core/repos/packages/agent-os/scripts/routing_consistency_checker.py)
3. [ANTIGRAVITY_CORE_V4_OPTIMIZATION](file:///Users/user/antigravity-core/docs/ki/ANTIGRAVITY_CORE_V4_OPTIMIZATION_2026-02-24.md)
