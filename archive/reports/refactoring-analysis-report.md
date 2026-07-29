# Antigravity Core — Refactoring Analysis Report

**Generated:** 2026-05-03  
**Scope:** `scripts/`, `.agent/workflows/`, `configs/`  
**Analysis Type:** Tech Debt, Dead Code, Config Consolidation, Large Files, Deprecated Patterns

---

## 1. PYTHON FILES >500 LINES (Should Be Split)

| File | Lines | Issue |
|------|-------|-------|
| `scripts/zera/zera-evolutionctl.py` | 2850 | **PRIORITY: High** — Monolithic 2850-line controller. Contains 15+ subcommands in a single file. Should be split into per-command modules. |
| `scripts/legacy-archive/swarmctl.py` | 2418 | **Consider archiving or removing** — in `legacy-archive/` but still large. |
| `scripts/internal/self_evolution_loop.py` | 1603 | **PRIORITY: High** — Complex 7-phase evolution loop. Consider breaking into phase-specific modules. |
| `configs/tooling/analyze_benchmark.py` | 1104 | **PRIORITY: Medium** — 1100-line benchmark pipeline. Split into: config loading, result parsing, report generation, visualization. |
| `scripts/obsidian/obsidian_project.py` | 899 | **PRIORITY: Medium** — 899 lines for project bootstrap. Split: project discovery, vault sync, canonical note management. |
| `scripts/zera/test_zera_evolutionctl.py` | 729 | Test file, consider if test data setup can be factored into fixtures. |
| `scripts/validation/check_zera_hardening.py` | 690 | **PRIORITY: Medium** — Validation script. Consider splitting by validation domain (governance, safety, promotion). |
| `scripts/internal/reliability_orchestrator.py` | 545 | **PRIORITY: Medium** — 545 lines. Split: orchestrator core, bucket execution, telemetry. |
| `scripts/mcp_test_harness.py` | 510 | **PRIORITY: Low** — Just over 500. Consider splitting test framework vs server implementations. |

---

## 2. DUPLICATE / NEAR-DUPLICATE FILES

### 2.1 Identical Files (MD5 Match)
| File A | File B | Action |
|--------|--------|--------|
| `configs/skills/visual-intelligence/scripts/scan_pinterest.py` | `.agent/skills/visual-intelligence/scripts/scan_pinterest.py` | **DEDUP:** Remove one copy, create symlink or single canonical location |

### 2.2 Near-Duplicate Wrapper Pattern (Root vs Internal)
These root scripts are thin wrappers that delegate to `scripts/internal/`:

| Wrapper | Delegates To | Recommendation |
|---------|--------------|----------------|
| `scripts/re_catalog.py` | `scripts/internal/re_catalog.py` | **REFACTOR:** Remove wrapper, update all callers to use `internal/` directly, or add `internal/` to PATH |
| `scripts/reliability_orchestrator.py` | `scripts/internal/reliability_orchestrator.py` | **NOTE:** These have DIFFERENT implementations — not just wrappers. The root one imports `runpy` and adds routing logic. Keep but document intent. |
| `scripts/zera_command_runtime.py` | `scripts/zera/zera_command_runtime.py` | **REFACTOR:** Root is wrapper, internal is canonical. Consolidate. |
| `scripts/test_mcp_profiles.py` | `scripts/internal/test_mcp_profiles.py` | **REFACTOR:** Root is wrapper only. Remove root, update callers. |
| `scripts/beta_manager.py` | `scripts/internal/beta_manager.py` | **DIFF:** Files appear identical. Remove one. |

### 2.3 Duplicate Configs (Identical Content)
| File A | File B | MD5 |
|--------|--------|-----|
| `configs/tooling/repo_aliases_policy.json` | `configs/tooling/_archived/repo_aliases_policy.json` | Same (68e3ff54) |

---

## 3. CONFIG FILES THAT COULD BE CONSOLIDATED

### 3.1 Schema Files — Duplicate Locations
| Legacy Location | Canonical Location | Status |
|-----------------|-------------------|--------|
| `configs/schemas/agent.schema.yaml` (1506 bytes) | `configs/registry/schemas/agent.schema.yaml` (2814 bytes) | **Different versions — needs merge** |
| `configs/schemas/skill.schema.yaml` (631 bytes) | `configs/registry/schemas/skill.schema.yaml` (0 bytes — EMPTY) | **Remove registry/schemas/skill.schema.yaml, promote configs/schemas/** |
| `configs/schemas/workflow.schema.yaml` (978 bytes) | `configs/registry/schemas/workflow.schema.yaml` (0 bytes — EMPTY) | **Remove registry/schemas/workflow.schema.yaml, promote configs/schemas/** |

**Recommendation:** Deprecate `configs/schemas/` in favor of `configs/registry/schemas/`, or merge them.

### 3.2 Empty Schema Placeholders (Dead Code)
These files are 0 bytes and serve no purpose:
- `configs/registry/schemas/adapter.schema.yaml` (0 lines)
- `configs/registry/schemas/persona.schema.yaml` (0 lines)
- `configs/registry/schemas/skill.schema.yaml` (0 lines)
- `configs/registry/schemas/workflow.schema.yaml` (0 lines)

**Action:** Either implement these schemas or remove the empty files.

### 3.3 Similar Trace Schemas (Possible Consolidation)
| File | Lines | Purpose |
|------|-------|---------|
| `configs/tooling/agent_os_trace_schema.json` | 758 | Agent OS trace format |
| `configs/tooling/trace_schema.json` | 757 | Generic trace format |

**Recommendation:** Compare schemas and determine if one can be a subset of the other.

### 3.4 Handoff Contract Duplication
| File | Purpose |
|------|---------|
| `configs/orchestrator/handoff_contract.json` | Orchestrator handoff contract |
| `configs/tooling/handoff_contract.json` | Tooling handoff contract |

**Recommendation:** These have different schemas (different required fields). Keep separate but rename one to clarify purpose (e.g., `tooling_execution_contract.json`).

### 3.5 Deprecated Config Files
- `configs/tooling/model_routing.json.DEPRECATED` (should be removed or migrated)
- `configs/tooling/_archived/` directory (7 files, all deprecated — consider cleanup)

---

## 4. OUTDATED PATTERNS / DEPRECATED APIS

### 4.1 `from __future__ import annotations` Overuse
**33 Python files** use `from __future__ import annotations`. This is unnecessary in Python 3.10+ for type hints using the `|` union syntax.

**Affected files include:**
- `scripts/zera/zera-evolutionctl.py:17`
- `scripts/legacy-archive/swarmctl.py:3`
- `scripts/internal/self_evolution_loop.py:28`
- And 30 others

**Action:** Remove `from __future__ import annotations` if running Python 3.10+.

### 4.2 `yaml.load()` Without Safe Loader
No occurrences found (all use `yaml.safe_load` or `json.loads`). ✅

### 4.3 `os.execv()` Usage
Found in `scripts/re_catalog.py:19` — used for process replacement pattern.

**Pattern:**
```python
os.execv(sys.executable, [sys.executable, str(target), *sys.argv[1:]])
```

**Alternative:** Consider `subprocess.run()` for cleaner code.

### 4.4 Legacy Archive Directory
`scripts/legacy-archive/` contains 6 files that appear unused:
- `agent-runtime.py`
- `agent.py`
- `router.py`
- `swarmctl.py` (2418 lines)
- `test-swarmctl-benchmark.py`
- `quick-start-remediation.sh`
- `.env-router.sh`

**Recommendation:** Archive to `archive/legacy/` with timestamp, or remove if no longer referenced.

### 4.5 Deprecated Status References
Found in `scripts/validation/lint_registry.py:146-169` — validates deprecated skills but the deprecated skills themselves may be dead code.

---

## 5. CIRCULAR IMPORT ANALYSIS

**No circular imports detected** in the focused scope (`scripts/`, `.agent/`, `configs/`).

The codebase uses:
- `runpy.run_path()` for dynamic script loading (bypasses static import analysis)
- No Python packages with cross-referencing `__init__.py` imports

**Note:** If circular imports exist, they would likely be in the `repos/` subdirectories (excluded from this analysis).

---

## 6. UNUSED IMPORTS / DEAD CODE

### 6.1 Unused `import runpy` in Wrapper Scripts
Three scripts import `runpy` but appear to only use `subprocess.run()`:
- `scripts/zera_command_runtime.py:5`
- `scripts/test_mcp_profiles.py:4`
- `scripts/reliability_orchestrator.py:4`

### 6.2 Dead Code — Empty Files
- `configs/registry/schemas/adapter.schema.yaml` (0 bytes)
- `configs/registry/schemas/persona.schema.yaml` (0 bytes)
- `configs/registry/schemas/skill.schema.yaml` (0 bytes)
- `configs/registry/schemas/workflow.schema.yaml` (0 bytes)

### 6.3 Orphaned Workflow Files
`.agent/workflows/legacy/` contains 11 workflow markdown files that may be superseded:
- `cli-bonsai.md`
- `cli-codex.md`
- `cli-kilo.md`
- `cli-opencode.md`
- `cli-qwen.md`
- `multi-agent-routing-v3-free-first.md`
- And others

---

## 7. CONFIGURATION FRAGMENTATION

**210 config files** in `configs/` directory. Key areas for consolidation:

### 7.1 Redundant Taxonomy Files
`configs/registry/taxonomies/` contains 5 files:
- `domains.yaml`
- `phases.yaml`
- `priorities.yaml`
- `risk-levels.yaml`
- `tools.yaml`

**Check:** Are these used by any scripts? If not, they may be dead config.

### 7.2 Duplicate Adapter Configurations
`configs/adapters/antigravity/` and `configs/adapters/hermes/` have parallel structures:
- `adapter.yaml`
- `agent-map.yaml`
- `skill-map.yaml`
- `wrappers/execution-builder.yaml`
- `wrappers/research-repo-scout.yaml`
- `wrappers/review-critic.yaml`

This pattern duplication is intentional but should be documented.

---

## 8. SUMMARY OF RECOMMENDATIONS

| Priority | Category | Action | Files |
|----------|----------|--------|-------|
| **P0** | Consolidation | Remove duplicate `scan_pinterest.py` | 2 |
| **P0** | Consolidation | Remove wrapper scripts (`re_catalog.py`, `test_mcp_profiles.py`) or document | 2 |
| **P1** | Split | Break `zera-evolutionctl.py` (2850 lines) | 1 |
| **P1** | Split | Break `self_evolution_loop.py` (1603 lines) | 1 |
| **P1** | Dead Code | Remove empty schema files in `registry/schemas/` | 4 |
| **P1** | Consolidation | Merge/resolve `configs/schemas/` vs `configs/registry/schemas/` | 6 |
| **P2** | Split | Break `analyze_benchmark.py`, `check_zera_hardening.py` | 2 |
| **P2** | Cleanup | Remove deprecated config files in `_archived/` | 7 |
| **P3** | Modernization | Remove `from __future__ import annotations` (33 files) | 33 |
| **P3** | Documentation | Archive or remove `scripts/legacy-archive/` | 6 |

---

## 9. ESTIMATED REFACTORING EFFORT

| Task | Estimated Hours |
|------|-----------------|
| Remove duplicate files | 1 |
| Consolidate wrapper scripts | 2 |
| Split `zera-evolutionctl.py` | 8 |
| Split `self_evolution_loop.py` | 6 |
| Remove empty schemas & merge schema dirs | 3 |
| Remove deprecated configs | 2 |
| Remove `__future__` imports | 1 |
| Archive legacy scripts | 2 |
| **Total** | **~25 hours** |

---

*End of Report*
