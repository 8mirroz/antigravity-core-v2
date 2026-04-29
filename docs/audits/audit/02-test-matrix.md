# 02 — Test Matrix

**Date:** 2026-04-08  
**Status Legend:** ✅ PASS | ❌ FAIL | ⚠️ PARTIAL | ⏭️ NOT RUN (blocked)

---

## 1. STRUCTURE TESTS

| # | Test Name | Objective | Status | Severity | Findings | Required Fix |
|---|-----------|-----------|--------|----------|----------|-------------|
| S1 | Required folder existence | Verify all declared directories exist | ✅ PASS | — | All declared dirs present | — |
| S2 | Required file existence | Verify critical config files exist | ⚠️ PARTIAL | MEDIUM | `phases.yaml`, `budgets.yaml` empty; `runtimes.yaml`, `routing.yaml` unreadable | Populate or remove empty files |
| S3 | Invalid placement detection | Check for files in wrong locations | ❌ FAIL | LOW | `Zera/` at root (should be under `configs/personas/`); `~/` in repo root | Move to correct locations |
| S4 | Empty critical layer detection | Detect empty directories in critical paths | ❌ FAIL | CRITICAL | `adapters/*/templates/` (4 dirs), `adapters/*/wrappers/` (2 dirs), `configs/policies/`, `configs/registry/personas/`, `configs/registry/agents/{design,data,growth}/` | Populate or remove |
| S5 | Unexpected files in canonical registry | Detect non-registry files in registry/ | ⚠️ PARTIAL | LOW | 15 skill YAMLs at root of `registry/skills/` (should be in subdirs) | Reorganize into category subdirs |
| S6 | Naming structure validation | Validate kebab-case IDs, version formats | ✅ PASS | — | All checked agents follow naming conventions | — |

## 2. SCHEMA TESTS

| # | Test Name | Objective | Status | Severity | Findings | Required Fix |
|---|-----------|-----------|--------|----------|----------|-------------|
| SC1 | Agent schema validation | Validate all agents against `agent.schema.yaml` | ⏭️ NOT RUN | HIGH | No validation script exists; manual check shows core 5 agents have valid frontmatter but fields like `output_contract` missing | Create validation script |
| SC2 | Skill schema validation | Validate all skills against `skill.schema.yaml` | ❌ FAIL | HIGH | 15 registry skills exist but none validated against schema; 3 imported skills have `exec_path` to deleted files | Create validator; fix broken exec_paths |
| SC3 | Workflow schema validation | Validate workflows against `workflow.schema.yaml` | ❌ FAIL | CRITICAL | `path-swarm.yaml` references non-existent `review-security-audit` agent | Fix reference or create agent |
| SC4 | Persona schema validation | Validate persona definitions | ⏭️ NOT RUN | MEDIUM | `configs/registry/personas/` is empty; only `configs/personas/zera/` exists | Populate registry personas or merge directories |
| SC5 | Adapter schema validation | Validate adapter configs | ⚠️ PARTIAL | HIGH | `adapter.yaml`, `agent-map.yaml`, `skill-map.yaml` exist for both runtimes but no schema declared for adapters | Create adapter schema; validate |
| SC6 | Metadata completeness | Check for missing required metadata fields | ⚠️ PARTIAL | MEDIUM | Core agents have `inputs`, `outputs`, `risk_level` but imported agents vary in completeness | Enforce minimum metadata across all agents |

## 3. REFERENCE TESTS

| # | Test Name | Objective | Status | Severity | Findings | Required Fix |
|---|-----------|-----------|--------|----------|----------|-------------|
| R1 | Missing referenced skills | Verify all skills referenced by agents exist | ⏭️ NOT RUN | HIGH | Core agents reference skills like `delegate-tasks`, `synthesize-results` — no corresponding skill YAML in registry | Create missing skill definitions or update agent references |
| R2 | Missing referenced personas | Verify all personas referenced by agents exist | ❌ FAIL | HIGH | Agents reference `executive`, `operator`, `consultant`, `critic` — but `configs/registry/personas/` is empty | Create persona definitions |
| R3 | Missing workflow stage agents | Verify all agents referenced in workflows exist | ❌ FAIL | CRITICAL | `path-swarm.yaml` stage `audit` references `review-security-audit` — NO FILE | Create agent or change reference |
| R4 | Broken policy refs | Verify policy references resolve | ❌ FAIL | MEDIUM | `configs/policies/` is empty — any policy reference is broken | Populate policies directory |
| R5 | Duplicate IDs | Detect duplicate agent/skill/workflow IDs | ❌ FAIL | HIGH | Skills duplicated in `catalog.json` — same IDs listed with both `.agent/skills/` and `configs/skills/` paths | Deduplicate catalog |
| R6 | Orphan entities | Detect entities with no references | ⚠️ PARTIAL | MEDIUM | 117 wshobson agents are orphaned from index; 15 root-level skill YAMLs may be orphaned | Index or archive |
| R7 | Index integrity | Verify indexes match actual entities | ❌ FAIL | CRITICAL | Agents index: 5 of 130; Skills index: 0 of 15+; Workflows index: 0 of 6 | Rebuild all indexes |

## 4. ADAPTER TESTS

| # | Test Name | Objective | Status | Severity | Findings | Required Fix |
|---|-----------|-----------|--------|----------|----------|-------------|
| A1 | Antigravity compile path | Compile canonical agent → Antigravity artifact | ❌ FAIL | CRITICAL | `templates/` and `wrappers/` directories are EMPTY — no compile path exists | Create templates and wrappers for all 5 mapped agents |
| A2 | Hermes compile path | Compile canonical agent → Hermes artifact | ❌ FAIL | CRITICAL | `templates/` and `wrappers/` directories are EMPTY — no compile path exists | Create templates and wrappers for all 3 mapped agents |
| A3 | Wrapper existence | Verify runtime wrappers for all mapped agents | ❌ FAIL | CRITICAL | Zero wrappers exist for either runtime | Create wrapper files |
| A4 | Wrapper compatibility | Verify wrappers match runtime capabilities | ⏭️ NOT RUN | HIGH | Cannot test — no wrappers exist | Create wrappers first |
| A5 | Unsupported capability detection | Check for capabilities declared but not supported | ⚠️ PARTIAL | MEDIUM | Hermes declares `filesystem: limited`, `repo_editing: limited` but agent-map declares `execution-builder: enabled: false` correctly | Add capability mismatch validation |
| A6 | Skill execution mapping | Verify all skills have runtime-specific implementations | ❌ FAIL | HIGH | Only 6 skills mapped in Antigravity, 3 in Hermes; no implementation details | Complete skill maps |
| A7 | Workflow mapping validation | Verify workflows can be executed on each runtime | ❌ FAIL | CRITICAL | No workflow-to-runtime mapping exists beyond agent-map entries | Create workflow mapping layer |
| A8 | Permissions mapping validation | Verify permissions are correctly mapped per runtime | ⏭️ NOT RUN | HIGH | `permissions.yaml` unreadable | Fix permissions.yaml first |

## 5. ROUTING TESTS

| # | Test Name | Objective | Status | Severity | Findings | Required Fix |
|---|-----------|-----------|--------|----------|----------|-------------|
| RT1 | Tier selection | Verify C1-C5 tiers select correct models | ⚠️ PARTIAL | MEDIUM | Tiers defined with model aliases but `$` variable expansion not validated at rest | Implement variable resolver or inline values |
| RT2 | Ambiguous routing | Detect tasks that could match multiple tiers | ⏭️ NOT RUN | MEDIUM | No routing test harness exists | Create routing test harness |
| RT3 | Fallback behavior | Verify fallback chains are viable | ⚠️ PARTIAL | HIGH | Fallbacks reference valid model aliases but some point to premium providers (e.g., `anthropic/claude-3.5-opus`) that may not be available | Verify provider availability |
| RT4 | Phase-aware routing | Verify routing respects execution phases | ❌ FAIL | HIGH | `phases.yaml` is EMPTY — no phase definitions exist | Populate phases.yaml |
| RT5 | Model alias correctness | Verify all model aliases resolve to actual models | ⚠️ PARTIAL | MEDIUM | All aliases in `models.yaml` are defined, but `$` variable chaining (e.g., `MODEL_FAST_STABILITY: "$MODEL_ENGINEER_PRIMARY"`) creates indirect resolution | Validate chain resolution |
| RT6 | Runtime selection | Verify correct runtime is selected for task type | ❌ FAIL | HIGH | No runtime selection logic beyond adapter declarations; no `runtimes.yaml` content | Create runtime selection rules |

## 6. PERMISSION TESTS

| # | Test Name | Objective | Status | Severity | Findings | Required Fix |
|---|-----------|-----------|--------|----------|----------|-------------|
| P1 | Overexposure of tools | Detect agents with excessive tool access | ⏭️ NOT RUN | HIGH | `permissions.yaml` unreadable | Fix permissions.yaml first |
| P2 | Missing required permissions | Detect agents lacking needed tools | ⏭️ NOT RUN | MEDIUM | Cannot assess without readable permissions file | Fix permissions.yaml first |
| P3 | Conflicting permission grants | Detect contradictory permissions | ⏭️ NOT RUN | HIGH | Cannot assess | Fix permissions.yaml first |
| P4 | Unsafe defaults | Check for overly permissive default grants | ⏭️ NOT RUN | HIGH | Cannot assess | Fix permissions.yaml first |
| P5 | Privilege escalation risk | Detect paths for unauthorized privilege increase | ⏭️ NOT RUN | CRITICAL | No enforcement mechanism for any declared permissions | Implement permission enforcement |

## 7. WORKFLOW TESTS

| # | Test Name | Objective | Status | Severity | Findings | Required Fix |
|---|-----------|-----------|--------|----------|----------|-------------|
| W1 | path-fast dry-run | Verify C1-C2 fast path can execute | ⚠️ PARTIAL | HIGH | Stages reference `execution-builder` (exists) and `review-qa-auditor` (exists); completion criteria defined; no adapter templates to compile agents | Create adapter templates |
| W2 | path-quality dry-run | Verify C3 quality path can execute | ⚠️ PARTIAL | HIGH | All 4 stage agents exist; completion criteria defined; no adapter templates | Create adapter templates |
| W3 | path-swarm dry-run | Verify C4-C5 swarm path can execute | ❌ FAIL | CRITICAL | Stage 4 references `review-security-audit` — AGENT DOES NOT EXIST. Workflow cannot complete. | Create agent or fix reference |
| W4 | Stage transitions | Verify valid stage-to-stage transitions | ⏭️ NOT RUN | MEDIUM | No transition validation logic exists | Create transition validator |
| W5 | Completion criteria | Verify workflows have exit conditions | ✅ PASS | — | All 3 tiered workflows have `completion_criteria` defined | — |
| W6 | Retry logic | Verify retry mechanisms exist | ⚠️ PARTIAL | MEDIUM | `ralph_loop` configured in router but no per-workflow retry logic | Add retry to workflow definitions |
| W7 | Dead-end detection | Detect workflows with no exit path | ⏭️ NOT RUN | MEDIUM | No analysis tool exists | Create workflow analyzer |
| W8 | Loop detection | Detect infinite loops in workflows | ⏭️ NOT RUN | MEDIUM | `ralph_loop` has `max_iterations_cap: 7` which is good; no loop detection for workflows | Add loop detection |

## 8. ROLE BOUNDARY TESTS

| # | Test Name | Objective | Status | Severity | Findings | Required Fix |
|---|-----------|-----------|--------|----------|----------|-------------|
| RB1 | Role duplication | Detect overlapping responsibilities | ❌ FAIL | HIGH | 117 wshobson agents overlap heavily with canonical roles (e.g., `code-reviewer` vs `review-critic`, `cloud-architect` vs `architecture-systems-architect`) | Deduplicate or quarantine imported pack |
| RB2 | Scope overlap | Detect agents with overlapping mission scope | ❌ FAIL | HIGH | Multiple reviewer-type agents: `review-critic`, `review-qa-auditor`, plus wshobson `code-reviewer`, `architect-review`, `conductor-validator` | Define clear boundaries |
| RB3 | Impossible missions | Detect agents with impossible missions under actual runtime | ⚠️ PARTIAL | MEDIUM | Some wshobson agents require capabilities not declared by any runtime (e.g., `firmware-analyst`, `minecraft-bukkit-pro`) | Map to runtime capabilities or archive |
| RB4 | Reviewer/executor confusion | Verify reviewers cannot execute code | ⚠️ PARTIAL | MEDIUM | Role contracts declare `forbidden_from: Direct code modification` for reviewer; but imported agents don't have this constraint | Apply role contracts to imported agents |
| RB5 | Planner/implementer confusion | Verify planners don't implement | ⚠️ PARTIAL | MEDIUM | `core-orchestrator` has `forbidden_from: write implementation code directly` — good; but no enforcement | Add enforcement mechanism |

## 9. INSTALLATION TESTS

| # | Test Name | Objective | Status | Severity | Findings | Required Fix |
|---|-----------|-----------|--------|----------|----------|-------------|
| I1 | Fresh install simulation | Verify install works from scratch | ⏭️ NOT RUN | HIGH | `make install` exists but depends on `uv` and Node.js; no fresh install test | Create install test |
| I2 | Partial install recovery | Verify recovery from interrupted install | ⏭️ NOT RUN | HIGH | No recovery mechanism defined | Define recovery procedure |
| I3 | Idempotent rerun | Verify `make install` can be rerun safely | ⏭️ NOT RUN | MEDIUM | `npm install` and `uv sync` are idempotent; but config generation is not tested | Add idempotency test |
| I4 | Reinstall safety | Verify reinstall doesn't overwrite customizations | ❌ FAIL | HIGH | No mechanism to preserve local customizations during reinstall | Create preservation logic |
| I5 | Post-install registry integrity | Verify registry is correct after install | ❌ FAIL | CRITICAL | Current state shows stale indexes — install doesn't rebuild indexes | Add index rebuild to install |
| I6 | Post-install adapter integrity | Verify adapters are correct after install | ❌ FAIL | CRITICAL | Adapter templates/wrappers are EMPTY — install doesn't populate them | Add adapter compilation to install |

## 10. UPDATE TESTS

| # | Test Name | Objective | Status | Severity | Findings | Required Fix |
|---|-----------|-----------|--------|----------|----------|-------------|
| U1 | Update from older state | Verify update path exists | ❌ FAIL | HIGH | `auto_update.py` exists but no version comparison, no migration rules | Add versioning and migration |
| U2 | Migration path correctness | Verify migrations preserve data | ⏭️ NOT RUN | HIGH | No migration rules defined | Define migration rules |
| U3 | Preservation of local modifications | Verify local customizations survive update | ❌ FAIL | CRITICAL | No mechanism to identify/preserve local modifications | Create modification tracking |
| U4 | Deprecation handling | Verify deprecated entities are handled correctly | ⚠️ PARTIAL | MEDIUM | `.DEPRECATED` files exist but no deprecation process | Create deprecation workflow |
| U5 | Rollback viability | Verify rollback path exists | ❌ FAIL | CRITICAL | No rollback mechanism defined | Create rollback procedure |
| U6 | Post-update regression | Verify updates don't break existing functionality | ⏭️ NOT RUN | HIGH | No post-update validation defined | Add post-update checks |

## 11. REAL TASK SIMULATION

| # | Simulation | Route | Status | Failure Point | Root Cause | Fix Required |
|---|-----------|-------|--------|---------------|------------|-------------|
| SIM1 | Find repos → shortlist | C2 → path-fast | ❌ FAIL | Cannot compile `execution-builder` for any runtime | Empty adapter templates | Create adapter templates |
| SIM2 | Audit configs → remediation | C3 → path-quality | ❌ FAIL | Cannot compile any stage agent | Empty adapter templates | Create adapter templates |
| SIM3 | System design from brief | C4 → path-swarm | ❌ FAIL | `review-security-audit` agent missing; cannot compile any agent | Missing agent + empty adapters | Create agent + templates |
| SIM4 | Convert brief → workflow | C3 → path-quality | ❌ FAIL | Cannot compile agents; persona references empty | Empty adapters + empty personas | Create adapters + personas |
| SIM5 | Validate adapters | C2 → path-fast | ⚠️ BLOCKED | Adapters exist but are hollow — cannot validate emptiness | Chicken-and-egg problem | Manual bootstrap required |
| SIM6 | Import external agent pack | N/A | ❌ FAIL | No quarantine, no import governance, no schema validation | Missing import pipeline | Create import workflow |
| SIM7 | Research → execution handoff | C4 → path-swarm | ❌ FAIL | Swarm workflow broken at audit stage; no adapter templates | Missing agent + empty adapters | Fix workflow + create templates |
| SIM8 | Hermes planning + Antigravity impl + Hermes review | C5 → path-swarm | ❌ FAIL | No runtime selection logic; empty adapters; missing agent | Multiple systemic issues | Full adapter layer rebuild |

## 12. REGRESSION TESTS

| # | Test Name | Objective | Status | Severity | Findings | Required Fix |
|---|-----------|-----------|--------|----------|----------|-------------|
| RG1 | Safe addition of new agent | Verify adding agent doesn't break registry | ⏭️ NOT RUN | MEDIUM | No validation gate for new agents | Create agent addition gate |
| RG2 | Safe addition of new skill | Verify adding skill doesn't break registry | ⏭️ NOT RUN | MEDIUM | No skill validation exists | Create skill validation gate |
| RG3 | Safe adapter edit | Verify adapter changes don't break compilation | ⏭️ NOT RUN | HIGH | No compilation to test against | Create adapter tests |
| RG4 | Safe import of upstream pack | Verify imported pack doesn't collide | ❌ FAIL | CRITICAL | 117 wshobson agents imported without collision check | Already broken — needs remediation |
| RG5 | Safe deprecation of agent | Verify removing agent doesn't break workflows | ❌ FAIL | HIGH | No deprecation process; broken workflows already exist | Create deprecation workflow |
| RG6 | Safe rerun of compiler/linter/indexer | Verify rebuild is safe | ⏭️ NOT RUN | MEDIUM | No compiler/linter/indexer tools exist | Create tooling first |
