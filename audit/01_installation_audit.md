# 01 — Installation Audit

**Date:** 2026-04-08  
**Auditor:** Codex-Native Runtime Integrator  
**Scope:** Full structural and semantic audit of Antigravity Core v5-refactor

---

## Executive Verdict

| Dimension | Status |
|-----------|--------|
| **Installation Status** | Structurally installed but nonfunctional |
| **Functional Status** | Partially functional — critical broken references prevent real task execution |
| **Adaptation Status** | Not adapted — adapter templates/wrappers are EMPTY directories |
| **Update Safety Status** | Unsafe — no rollback path, no version discipline, no migration strategy |
| **Readiness Score** | **3.5 / 10** |
| **Risk Score** | **7.5 / 10** (high risk) |

## Current State Classification

**Classification: STRUCTURALLY INSTALLED BUT NONFUNCTIONAL**

The system has a clean directory hierarchy, a registry of agents/skills/workflows, orchestrator configs, and adapter directories. However:

- Adapter templates and wrappers directories are **completely empty** — agents cannot be compiled into runtime artifacts
- Registry indexes are **stale/incomplete** — only 5 of 130+ agents indexed; skills index is `[]`; workflows index is `[]`
- **3 imported skills reference deleted files** — `dna_injector.py`, `semantic_router.py`, `model_prober.py` all deleted from sandbox
- **1 workflow references a non-existent agent** — `path-swarm.yaml` references `review-security-audit` which has no file
- **2 directories are empty but declared** — `configs/registry/agents/design/` and `configs/registry/agents/data/` and `configs/registry/agents/growth/`
- **117 imported agents** (wshobson pack) exist but are **not indexed** and have **no adapter mappings**
- **policies directory is empty** — `configs/policies/` exists but contains nothing
- **No version/release discipline** — no CHANGELOG, no release tags, no version file for the overall system
- **No rollback strategy** — no backup/rollback mechanism defined

---

## What Works

1. **Canonical registry structure** — directory layout is clean and well-organized
2. **Core 5 agents are defined** — `core-orchestrator`, `execution-builder`, `review-critic`, `research-repo-scout`, `architecture-system-designer` all have valid frontmatter
3. **Router tiers (C1-C5)** — properly defined with model aliases, fallback chains, max_tools limits
4. **Model registry** — `models.yaml` has a complete tier system with aliases and fallback chains
5. **Completion gates** — `completion_gates.yaml` has well-defined DoD requirements per tier
6. **7 role contracts** — engineer, architect, reviewer, orchestrator, council, design_lead, routine_worker
7. **Runtime adapters exist** — both Antigravity and Hermes have `adapter.yaml`, `agent-map.yaml`, `skill-map.yaml`
8. **Skill manifests** — `.agent/skills/` has 42 published skills with SKILL.md files
9. **Zera persona** — complete with constitution, identity, safety, modes, memory schema
10. **Makefile** — provides install, test, quality, update, benchmark targets
11. **Quality check script** — `scripts/run_quality_checks.sh` exists with pass/fail reporting
12. **Memory system** — `.agent/memory/` has memory.jsonl, indexes, goal-stack.json
13. **Workflow definitions** — 6 canonical workflows defined in `configs/registry/workflows/`
14. **40 workflow files** in `.agent/workflows/` (with backup)
15. **Vertical packs** — 6 packs defined (coding, estimator, excel, pdf, research, strategy)
16. **Checklists** — DEFINITION_OF_DONE and SYSTEM_CHANGE_RELEASE_CHECKLIST exist
17. **DEPRECATED files tracked** — 2 `.DEPRECATED` files found and identifiable

---

## What Is Broken

### CRITICAL (blocks execution)

| # | Issue | Location | Severity | Detail |
|---|-------|----------|----------|--------|
| C1 | **Adapter templates empty** | `configs/adapters/antigravity/templates/` | CRITICAL | 0 files — agents cannot be compiled into Antigravity artifacts |
| C2 | **Adapter wrappers empty** | `configs/adapters/antigravity/wrappers/` | CRITICAL | 0 files — no runtime wrappers exist |
| C3 | **Hermes templates empty** | `configs/adapters/hermes/templates/` | CRITICAL | 0 files — agents cannot be compiled into Hermes artifacts |
| C4 | **Hermes wrappers empty** | `configs/adapters/hermes/wrappers/` | CRITICAL | 0 files — no runtime wrappers exist |
| C5 | **Broken skill exec_path: dna_injector** | `configs/registry/skills/imported/genius/obsidian-dna-inject.yaml` | CRITICAL | References `sandbox/tooling/dna_injector.py` — DELETED in git |
| C6 | **Broken skill exec_path: semantic_router** | `configs/registry/skills/imported/genius/semantic-discovery.yaml` | CRITICAL | References `sandbox/tooling/semantic_router.py` — DELETED in git |
| C7 | **Broken skill exec_path: model_prober** | `configs/registry/skills/imported/genius/model-prober.yaml` | CRITICAL | References `sandbox/tooling/model_prober.py` — DELETED in git |
| C8 | **Workflow references missing agent** | `configs/registry/workflows/path-swarm.yaml` | CRITICAL | References `review-security-audit` agent — NO FILE EXISTS |

### HIGH (breaks specific subsystems)

| # | Issue | Location | Severity | Detail |
|---|-------|----------|----------|--------|
| H1 | **Skills index empty** | `configs/registry/indexes/skills.index.yaml` | HIGH | Contains `skills: []` — zero skills indexed despite 15+ skill definitions |
| H2 | **Workflows index empty** | `configs/registry/indexes/workflows.index.yaml` | HIGH | Contains `workflows: []` — zero workflows indexed despite 6 workflow definitions |
| H3 | **Agents index incomplete** | `configs/registry/indexes/agents.index.yaml` | HIGH | Only 5 of ~130 agents indexed (117 wshobson imports missing) |
| H4 | **117 imported agents unindexed** | `configs/registry/agents/imported/wshobson/` | HIGH | Entire upstream pack is invisible to registry lookups |
| H5 | **Empty agent directories** | `configs/registry/agents/design/`, `data/`, `growth/` | HIGH | 3 declared categories with zero agents — dead space |
| H6 | **Policies directory empty** | `configs/policies/` | HIGH | Zero policy files despite declared purpose |
| H7 | **Duplicate skills in catalog** | `configs/orchestrator/catalog.json` | HIGH | Same skill IDs listed twice with different paths (`.agent/skills/` and `configs/skills/`) |
| H8 | **Empty personas registry** | `configs/registry/personas/` | HIGH | Zero persona definitions despite personas being referenced in agents |

### MEDIUM (degrades quality/safety)

| # | Issue | Location | Severity | Detail |
|---|-------|----------|----------|--------|
| M1 | **No version/release discipline** | root | MEDIUM | No CHANGELOG, no release tags, no system version file |
| M2 | **No rollback mechanism** | root | MEDIUM | No backup strategy, no rollback notes, no migration playbook |
| M3 | **No import governance** | root | MEDIUM | No policy for quarantining/importing upstream agent packs |
| M4 | **No local override policy** | root | MEDIUM | No documented rules for what can be locally modified vs upstream-synced |
| M5 | **No capability truth table** | root | MEDIUM | No matrix of what each runtime can/cannot actually do |
| M6 | **phases.yaml empty** | `configs/orchestrator/phases.yaml` | MEDIUM | Empty file — phases are referenced but not defined |
| M7 | **budgets.yaml empty** | `configs/orchestrator/budgets.yaml` | MEDIUM | Empty file — budget rules referenced but not defined |
| M8 | **runtimes.yaml not readable** | `configs/orchestrator/runtimes.yaml` | MEDIUM | File exists but could not be read (possible encoding/format issue) |
| M9 | **routing.yaml not readable** | `configs/orchestrator/routing.yaml` | MEDIUM | File exists but could not be read (empty or encoding issue) |
| M10 | **Skill exec_path missing validation** | `configs/registry/skills/` | MEDIUM | Skills declare exec_paths but no validator enforces existence |
| M11 | **`.DEPRECATED` files not archived** | 2 files | MEDIUM | Deprecated files still in tree, not moved to archive/ |
| M12 | **`repos/` layout diverged** | `repos/` | MEDIUM | Missing expected `apps/`, `telegram/`, `data/` subdirs from QWEN.md description |

### LOW (cosmetic/future-proofing)

| # | Issue | Location | Severity | Detail |
|---|-------|----------|----------|--------|
| L1 | **`~/` directory in root** | root | LOW | Unusual directory, appears misplaced |
| L2 | **`Zera/` directory at root** | root | LOW | Persona files at repo root instead of under `configs/personas/zera/` |
| L3 | **`explore/` directory** | root | LOW | Unknown purpose, not documented in structure |
| L4 | **`tmp/` directory** | root | LOW | Temp directory in repo root, should be in .gitignore |
| L5 | **`memory/` at root** | root | LOW | Duplicate of `.agent/memory/`? Unclear purpose |
| L6 | **`outputs/` directory** | root | LOW | Unknown ownership/lifecycle |
| L7 | **`wiki/` directory** | root | LOW | Wiki content location not standardized |
| L8 | **`genesis/` directory** | root | LOW | Unknown purpose |

---

## What Is Missing

### Missing Critical Infrastructure

| # | Missing Component | Why It Matters |
|---|------------------|----------------|
| MS1 | **Adapter compiler** | No tool to transform canonical agents → runtime artifacts |
| MS2 | **Registry linter** | No tool to validate schema, references, orphans, duplicates |
| MS3 | **Manifest builder** | No tool to regenerate `catalog.json` from registry state |
| MS4 | **Update detection + migration engine** | `auto_update.py` exists but no version comparison or migration rules |
| MS5 | **Rollback strategy** | No defined rollback path for failed updates or bad adaptations |
| MS6 | **Deprecation policy** | No rules for disabling/removing agents safely |
| MS7 | **Import governance** | No quarantine process for upstream packs (117 agents imported blindly) |
| MS8 | **Decision log / ADR for routing** | ADR-001 exists but no decision log for specific routing choices |
| MS9 | **Runtime capability matrix** | Adapter declares strengths/weaknesses but no capability truth table |
| MS10 | **Ownership model** | No documented ownership for agents/skills/workflows beyond `owner: core` |
| MS11 | **Quality gates for new agents** | No gate preventing unsafe/overlapping agents from entering registry |
| MS12 | **Disabled agents registry** | No list of disabled/suspended agents — all are implicitly "active" |
| MS13 | **Release versioning** | No `VERSION` file, no release tags, no changelog |
| MS14 | **Post-update validation** | No automated validation after updates or migrations |
| MS15 | **Local override policy** | No documented rules for what can be locally customized vs upstream-synced |

### Missing Execution Safety

| # | Missing Component | Why It Matters |
|---|------------------|----------------|
| MS16 | **Schema validation tooling** | Schemas exist (agent, skill, workflow) but no validation script runs them |
| MS17 | **Reference integrity checker** | No tool to detect broken agent→skill, workflow→agent references |
| MS18 | **Dry-run workflow executor** | No way to simulate a workflow without actual execution |
| MS19 | **Permission validator** | `permissions.yaml` exists but not readable; no permission audit tool |
| MS20 | **Context budget enforcer** | Adapters declare context_budget but no enforcement mechanism |

---

## What Is Being Overlooked

1. **117 upstream agents are running loose** — The `wshobson` import pack has 117 agents with no indexing, no adapter mapping, no quarantine, no capability validation. These could overlap with canonical roles, create duplicate responsibilities, and have no quality gates.

2. **The adapter layer is a hollow shell** — `adapter.yaml`, `agent-map.yaml`, `skill-map.yaml` files exist for both runtimes, but the `templates/` and `wrappers/` directories are **completely empty**. This means no agent can actually be compiled into a runtime artifact. The system looks ready but cannot execute.

3. **Empty indexes mean the registry is blind** — Skills index: `[]`. Workflows index: `[]`. Agents index: 5 of 130. Any lookup-based operation (discovery, routing, skill matching) will return incomplete or wrong results.

4. **Deleted sandbox tools still referenced** — Three skills point to Python scripts that have been deleted from git. If any agent tries to invoke these skills, it will fail with no fallback.

5. **The `path-swarm` workflow is broken** — It references `review-security-audit` agent which does not exist. Any C4/C5 task that follows this workflow will fail at the audit stage.

6. **No one owns the imported pack** — The `wshobson` agents have no local owner, no adaptation status, no mapping to either runtime, and no policy for review before use.

7. **Dual skill sources create confusion** — Skills exist in both `.agent/skills/` (42 published) and `configs/skills/` (13 domain packs). The `catalog.json` lists both, creating duplicate entries for the same skill IDs.

8. **Empty policy layer** — `configs/policies/` is declared but empty. Any policy-driven behavior (permission escalation, context budget enforcement, kill-switch behavior) has no policy definitions to reference.

---

## Structural Risks

1. **Registry-scale collapse risk** — 130+ agents with no indexing, no ownership model, and no import governance. Adding more will create an unmaintainable sprawl.

2. **Adapter rot** — Empty templates/wrappers mean the entire adapter layer is non-functional. Any future work that depends on compilation will silently fail.

3. **Silent routing failures** — With incomplete indexes and broken workflow references, task routing may select agents that don't exist or skip stages entirely.

4. **Upgrade trap** — No migration strategy, no version discipline, and no rollback means the next structural change could permanently break the system.

5. **False confidence** — The system has clean directories, well-written configs, and documented schemas. But the execution layer (adapters, indexes, compiled artifacts) is hollow. This is the "documentation cleaner than execution reality" anti-pattern (#20 from the audit checklist).

6. **Permission unknowns** — `permissions.yaml` could not be read. The system's security posture is opaque.

7. **Imported pack collision risk** — 117 wshobson agents likely overlap with canonical roles (e.g., `wshobson/code-reviewer.md` vs canonical `review-critic.md`, `wshobson/cloud-architect.md` vs canonical `architecture-*` agents).
