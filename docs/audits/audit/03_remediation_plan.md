# 03 — Remediation Plan

**Date:** 2026-04-08  
**Priority:** P0 (blocker) → P1 (high) → P2 (medium) → P3 (low)  
**Safety:** S1 (safe, no data loss) → S2 (requires backup) → S3 (destructive)

---

## P0: CRITICAL — Blocks All Execution

### R01: Create Adapter Templates for Antigravity
- **Target:** `configs/adapters/antigravity/templates/`
- **Action:** Create template files for all 3 agents in agent-map.yaml: `research-repo-scout`, `execution-builder`, `review-critic`
- **Reason:** Empty templates directory means zero compile path — system cannot execute any agent
- **Severity:** CRITICAL
- **Safety:** S1 (create-only, no risk)
- **Backup Required:** No
- **Expected Result:** 3 template files enabling agent compilation to Antigravity runtime

### R02: Create Adapter Wrappers for Antigravity
- **Target:** `configs/adapters/antigravity/wrappers/`
- **Action:** Create wrapper files for all 3 agents matching their runtime profiles
- **Reason:** Empty wrappers directory means no runtime adaptation
- **Severity:** CRITICAL
- **Safety:** S1
- **Backup Required:** No
- **Expected Result:** 3 wrapper files enabling runtime-specific behavior

### R03: Create Adapter Templates for Hermes
- **Target:** `configs/adapters/hermes/templates/`
- **Action:** Create template files for enabled agents: `research-repo-scout`, `review-critic` (execution-builder correctly disabled)
- **Reason:** Empty templates directory means Hermes cannot execute any agent
- **Severity:** CRITICAL
- **Safety:** S1
- **Backup Required:** No
- **Expected Result:** 2 template files for Hermes-compatible agents

### R04: Create Adapter Wrappers for Hermes
- **Target:** `configs/adapters/hermes/wrappers/`
- **Action:** Create wrapper files for Hermes agents with planner/reviewer modes
- **Reason:** Empty wrappers mean no runtime adaptation
- **Severity:** CRITICAL
- **Safety:** S1
- **Backup Required:** No
- **Expected Result:** 2 wrapper files for Hermes runtime

### R05: Fix Broken Workflow Reference — `review-security-audit`
- **Target:** `configs/registry/workflows/path-swarm.yaml`
- **Action:** Replace `review-security-audit` with `review-critic` (existing agent) OR create `review-security-audit` agent
- **Reason:** Workflow cannot execute — references non-existent agent
- **Severity:** CRITICAL
- **Safety:** S2 (modifies workflow definition)
- **Backup Required:** Yes (copy path-swarm.yaml before edit)
- **Expected Result:** Workflow stages all reference existing agents
- **Recommendation:** Create `review-security-audit` agent (more correct — security audit is distinct from general code review)

### R06: Fix Broken Skill exec_paths — 3 Deleted Files
- **Target:** `configs/registry/skills/imported/genius/` (3 files)
- **Action:** Either (a) restore deleted Python scripts, (b) mark skills as `status: deprecated`, or (c) update exec_paths to working implementations
- **Reason:** Skills reference deleted files — invocation will fail
- **Severity:** CRITICAL
- **Safety:** S2 (modifies skill definitions)
- **Backup Required:** Yes
- **Expected Result:** No skill references non-existent files
- **Recommendation:** Deprecate all 3 — they are sandbox tools not suitable for production

---

## P1: HIGH — Breaks Specific Subsystems

### R07: Rebuild Agents Index
- **Target:** `configs/registry/indexes/agents.index.yaml`
- **Action:** Regenerate index to include all agents: canonical 13 + 117 wshobson imports + research/design/etc.
- **Reason:** Index has 5 of 130 agents — registry discovery is broken
- **Severity:** HIGH
- **Safety:** S1 (regenerate index from existing files)
- **Backup Required:** Yes (backup current index)
- **Expected Result:** Complete agent index with all entities

### R08: Rebuild Skills Index
- **Target:** `configs/registry/indexes/skills.index.yaml`
- **Action:** Generate index from all skill YAML files in `configs/registry/skills/`
- **Reason:** Index is `[]` — skill discovery is non-functional
- **Severity:** HIGH
- **Safety:** S1
- **Backup Required:** Yes
- **Expected Result:** Index listing all 15+ registry skills

### R09: Rebuild Workflows Index
- **Target:** `configs/registry/indexes/workflows.index.yaml`
- **Action:** Generate index from all workflow YAML files in `configs/registry/workflows/`
- **Reason:** Index is `[]` — workflow discovery is non-functional
- **Severity:** HIGH
- **Safety:** S1
- **Backup Required:** Yes
- **Expected Result:** Index listing all 6 workflows

### R10: Create Persona Definitions
- **Target:** `configs/registry/personas/`
- **Action:** Create persona YAML files for all referenced personas: `executive`, `operator`, `consultant`, `critic`
- **Reason:** Agents reference personas but the registry has zero persona definitions
- **Severity:** HIGH
- **Safety:** S1
- **Backup Required:** No
- **Expected Result:** Persona definitions matching all agent references

### R11: Deduplicate Skills in catalog.json
- **Target:** `configs/orchestrator/catalog.json`
- **Action:** Remove duplicate skill entries — keep single canonical path per skill ID (prefer `.agent/skills/` for published skills)
- **Reason:** Same skill IDs listed twice creates ambiguity
- **Severity:** HIGH
- **Safety:** S2 (modifies catalog)
- **Backup Required:** Yes
- **Expected Result:** Each skill ID appears exactly once

### R12: Quarantine Imported Agent Pack
- **Target:** `configs/registry/agents/imported/wshobson/`
- **Action:** Create `import_status.yaml` manifest declaring: import source, import date, quarantine status, review status, collision report with canonical agents
- **Reason:** 117 agents imported without any governance — collision risk with canonical roles
- **Severity:** HIGH
- **Safety:** S1 (add-only)
- **Backup Required:** No
- **Expected Result:** Import is documented, quarantined, and collision-assessed

### R13: Populate or Remove Empty Agent Directories
- **Target:** `configs/registry/agents/design/`, `data/`, `growth/`
- **Action:** Either populate with agents or add `.quarantined` marker file explaining the directory is reserved
- **Reason:** Empty directories create false capacity
- **Severity:** HIGH
- **Safety:** S1
- **Backup Required:** No
- **Expected Result:** No empty declared directories without explanation

### R14: Create Missing `review-security-audit` Agent
- **Target:** `configs/registry/agents/review/review-security-audit.md`
- **Action:** Create agent definition for security audit specialist
- **Reason:** Referenced by `path-swarm.yaml` workflow
- **Severity:** HIGH (if chosen over R05)
- **Safety:** S1
- **Backup Required:** No
- **Expected Result:** Agent exists and workflow reference resolves

---

## P2: MEDIUM — Degrades Quality/Safety

### R15: Populate phases.yaml
- **Target:** `configs/orchestrator/phases.yaml`
- **Action:** Define execution phases: discovery, planning, implementation, evaluation, review, delivery
- **Reason:** Empty file — agents reference `allowed_phases` but no phase definitions exist
- **Severity:** MEDIUM
- **Safety:** S1
- **Backup Required:** No

### R16: Populate budgets.yaml
- **Target:** `configs/orchestrator/budgets.yaml`
- **Action:** Define context budget rules per agent category
- **Reason:** Empty file — adapters declare context_budget but no enforcement rules
- **Severity:** MEDIUM
- **Safety:** S1
- **Backup Required:** No

### R17: Fix or Remove Unreadable Configs
- **Target:** `configs/orchestrator/runtimes.yaml`, `routing.yaml`
- **Action:** Diagnose why files couldn't be read (encoding, permissions, empty) and fix
- **Reason:** Critical orchestrator configs inaccessible
- **Severity:** MEDIUM
- **Safety:** S2
- **Backup Required:** Yes

### R18: Create Registry Linter
- **Target:** `scripts/validation/lint_registry.py`
- **Action:** Create validation script that checks: schema compliance, reference integrity, orphan detection, duplicate IDs, empty directories
- **Reason:** No automated validation exists
- **Severity:** MEDIUM
- **Safety:** S1
- **Backup Required:** No

### R19: Archive Deprecated Files
- **Target:** `.DEPRECATED` files
- **Action:** Move to `audit/deprecated/` directory
- **Reason:** Deprecated files still in active tree
- **Severity:** MEDIUM
- **Safety:** S2 (moves files)
- **Backup Required:** Yes (already in git)

### R20: Populate policies Directory
- **Target:** `configs/policies/`
- **Action:** Create minimum policy files: `permission_policy.yaml`, `context_budget_policy.yaml`, `import_governance.yaml`
- **Reason:** Empty policy layer
- **Severity:** MEDIUM
- **Safety:** S1
- **Backup Required:** No

---

## P3: LOW — Cosmetic/Future-Proofing

### R21: Create VERSION file and CHANGELOG
- **Target:** Root `VERSION`, `CHANGELOG.md`
- **Action:** Add version tracking
- **Reason:** No release discipline
- **Severity:** LOW
- **Safety:** S1
- **Backup Required:** No

### R22: Move Zera/ to Standard Location
- **Target:** `Zera/` → merge into `configs/personas/zera/`
- **Action:** Move persona files to canonical location
- **Reason:** Persona files at repo root violates placement rules
- **Severity:** LOW
- **Safety:** S2 (moves files)
- **Backup Required:** Yes

### R23: Clean Root-Level Unknown Directories
- **Target:** `~/`, `explore/`, `tmp/`, `memory/`, `outputs/`, `wiki/`, `genesis/`, `logs/`
- **Action:** Document purpose of each or move to appropriate location
- **Reason:** Cluttered root, unclear ownership
- **Severity:** LOW
- **Safety:** S2
- **Backup Required:** Yes

### R24: Create Import Governance Policy
- **Target:** `configs/policies/import_governance.yaml`
- **Action:** Define rules for importing upstream agent packs: quarantine, review, collision check, indexing requirement
- **Reason:** 117 agents imported without governance
- **Severity:** LOW (future-proofing)
- **Safety:** S1
- **Backup Required:** No

### R25: Create Rollback Strategy Document
- **Target:** `configs/policies/rollback_strategy.md`
- **Action:** Define rollback procedure for failed updates, bad adaptations, broken imports
- **Reason:** No rollback path exists
- **Severity:** LOW (future-proofing)
- **Safety:** S1
- **Backup Required:** No
