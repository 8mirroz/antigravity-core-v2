# Antigravity Core Test Framework Validation Report
**Generated:** 2026-05-03  
**Repository:** /Users/user/antigravity-core

---

## 1. TEST SUITE EXECUTION RESULTS

### 1.1 pytest Suite (agent-os)

| Check | Status | Details |
|-------|--------|---------|
| **Collection** | ✅ PASS | 508 tests collected (7 skipped) |
| **Execution** | ⚠️ WARNING | 466 passed, 42 failed, 13 skipped |
| **Pass Rate** | 91.7% | Below 95% threshold |

### 1.2 Detailed Test Results

| Module | Passed | Failed | Status |
|--------|--------|--------|--------|
| test_adapter_and_toolrunner.py | 13 | 0 | ✅ PASS |
| test_agent_runtime_dispatch.py | 0 | 4 | ❌ FAIL |
| test_analyze_benchmark.py | 6 | 0 | ✅ PASS |
| test_approval_engine.py | 1 | 0 | ✅ PASS |
| test_auto_update_engine.py | 15 | 0 | ✅ PASS |
| test_config_validation.py | 11 | 1 | ⚠️ WARNING |
| test_eggent_design_guard.py | 0 | 5 | ❌ FAIL |
| test_eggent_escalation.py | 0 | 8 | ❌ FAIL |
| test_eggent_router_adapter.py | 0 | 8 | ❌ FAIL |
| test_swarmctl_trace_coverage.py | 2 | 1 | ⚠️ WARNING |
| test_swarmctl_wiki.py | 0 | 5 | ❌ FAIL |
| test_trace_validator.py | 0 | 3 | ❌ FAIL |

### 1.3 Failed Test Categories

**Category A: Missing Files/Configs (15 failures)**
- `test_eggent_router_adapter.py`: Missing Eggent profile file: `/Users/user/antigravity-core/docs/antiq-v3/antigravity-eggent-pack/task_spec.schema.json`
- `test_trace_validator.py`: Missing `/Users/user/antigravity-core/repos/packages/agent-os/configs/tooling/trace_schema.json`
- `test_config_validation.py`: Missing `AGENT_HARNESS_MAP.md`

**Category B: Configuration Mismatches (17 failures)**
- `test_swarmctl_wiki.py`: Wiki backend mismatch (`qmd` vs expected `tfidf`)
- `test_agent_runtime_dispatch.py`: Runtime registry context enrichment failures
- `test_eggent_design_guard.py`: Profile/contract validation failures

**Category C: Logic/Behavior Issues (10 failures)**
- `test_swarmctl_trace_coverage.py`: Event sequence emission issues
- `test_eggent_escalation.py`: Memory namespace and escalation logic failures

---

## 2. SCHEMA VALIDATION RESULTS

### 2.1 Router Config (router.yaml)

| Check | Status | Details |
|-------|--------|---------|
| Schema Validation | ✅ PASS | Validates against `router_schema.yaml` |
| Cross-References | ✅ PASS | All model references in fallback chains present |
| Required Fields | ✅ PASS | All C1-C5 tiers have required fields |

### 2.2 Models Config (models.yaml)

| Check | Status | Details |
|-------|--------|---------|
| Schema Structure | ✅ PASS | Has `version` and `models` root keys |
| Model Values | ✅ PASS | All model values are strings |
| Legacy Aliases | ✅ PASS | Agent model aliases properly defined |
| Hermes Profiles | ✅ PASS | Profile defaults properly configured |

### 2.3 Governance Config (repository_policy.yaml)

| Check | Status | Details |
|-------|--------|---------|
| Schema Structure | ✅ PASS | Has `version`, `hygiene`, `governance`, `validation` |
| Protected Files | ✅ PASS | Agents, governance configs properly protected |
| Hygiene Rules | ✅ PASS | Case style and path normalization defined |

### 2.4 Global Config Validation (scripts/internal/validate_global_configs.py)

| Check | Status | Details |
|-------|--------|---------|
| Global Configs | ✅ PASS | 11 YAML files validated |
| Orchestrator Configs | ✅ PASS | 22 YAML files validated |
| Memory Connectivity | ✅ PASS | Vault symlink and path accessible |
| Memory Maturity | ❌ FAIL | Pollution ratio 20.70% exceeds 10% critical threshold |
| Routing Arbitration | ❌ FAIL | Missing `arbitration_logic` key |
| Routing Audit Schema | ❌ FAIL | Missing `routing_audit_contract` key |
| Routing Intent Catalog | ❌ FAIL | Missing `routing_profiles` key |

---

## 3. SKILL VALIDATION SCRIPTS

### 3.1 scripts/validation/

| Script | Status | Details |
|--------|--------|---------|
| validate_router_schema.py | ✅ PASS | Router schema validation working |
| check_workflow_integrity.py | ⚠️ WARNING | Workflow catalog desync detected |
| check_rules_registry.py | ❌ FAIL | 19 schema errors in rules.registry.yaml |
| check_persona_enforcement.py | ⚠️ PARTIAL | Potential edge cases |
| check_provider_health.py | ⚠️ PARTIAL | External dependencies |
| lint_registry.py | ⚠️ PARTIAL | Minor linting issues |

### 3.2 Rules Registry Validation

```
ERROR: entry 'WORKSPACE_OPS' missing fields: dependencies, loader_scope, supersedes
ERROR: entry 'TECH_STANDARDS' missing fields: dependencies, loader_scope, supersedes
ERROR: entry 'GLOBAL_RULE_RU' missing fields: dependencies, loader_scope, supersedes
... (19 total schema violations)
```

---

## 4. TEST COVERAGE GAPS

### 4.1 Critical Gaps

| Area | Gap | Impact |
|------|-----|--------|
| Eggent Profile Loading | No fallback when pack path missing | 8 tests fail |
| Trace Schema | Schema file doesn't exist | 3 tests fail |
| Wiki Backend | Config mismatch (qmd vs tfidf) | 5 tests fail |
| Harness Map | AGENT_HARNESS_MAP.md missing | 1 test fails |

### 4.2 Moderate Gaps

| Area | Gap | Impact |
|------|-----|--------|
| Memory Maturity | 20.70% pollution vs 7% target | Validation script fails |
| Routing Arbitration | Schema mismatch | 1 validation script fails |
| Runtime Registry | Context enrichment issues | 4 tests fail |
| Workflow Integrity | 42 files vs 0 catalog entries | Potential config drift |

### 4.3 Missing Test Coverage

| Component | Coverage Status |
|-----------|-----------------|
| Skill validation scripts | Minimal unit tests |
| Zera runtime | Partial coverage |
| MCP profiles | Only smoke tests |
| Drift detection | Integration tests only |
| Evolutionctl | Unit tests in sandbox/ |

---

## 5. SUMMARY SCORECARD

### PASS/FAIL/WARNING Per Check

| Check | Result |
|-------|--------|
| **pytest Collection** | ✅ PASS |
| **pytest Execution** | ⚠️ WARNING (91.7% pass rate) |
| **router.yaml Schema** | ✅ PASS |
| **models.yaml Schema** | ✅ PASS |
| **governance YAML Schema** | ✅ PASS |
| **Global Config Validation** | ❌ FAIL |
| **Memory Connectivity** | ✅ PASS |
| **Memory Maturity** | ❌ FAIL |
| **Router Schema Validator** | ✅ PASS |
| **Workflow Integrity** | ⚠️ WARNING |
| **Rules Registry** | ❌ FAIL |
| **Skill Validation Scripts** | ⚠️ WARNING |

### Overall Assessment

| Metric | Value | Threshold | Status |
|--------|-------|-----------|--------|
| Test Pass Rate | 91.7% | 95% | ⚠️ BELOW |
| Schema Validation | 80% | 100% | ⚠️ BELOW |
| Config Integrity | 75% | 100% | ⚠️ BELOW |

---

## 6. RECOMMENDED ACTIONS

### Immediate (Critical)

1. **Create missing config files:**
   - `/Users/user/antigravity-core/docs/antiq-v3/antigravity-eggent-pack/task_spec.schema.json`
   - `/Users/user/antigravity-core/repos/packages/agent-os/configs/tooling/trace_schema.json`
   - `AGENT_HARNESS_MAP.md` in repo root

2. **Fix memory pollution:**
   - Address 77 drifted items in vault
   - Target: Reduce pollution from 20.70% to <7%

3. **Update routing config schemas:**
   - `routing_arbitration_rules.yaml`: Add `arbitration_logic` key
   - `routing_audit_schema.yaml`: Add `routing_audit_contract` key
   - `routing_intent_catalog.yaml`: Add `routing_profiles` key

### Short-term (High Priority)

4. **Fix wiki backend configuration:**
   - Align `qmd` vs `tfidf` backend expectation

5. **Update rules registry schema:**
   - Add `dependencies`, `loader_scope`, `supersedes` fields to entries

6. **Sync workflow catalog:**
   - 42 workflow files on disk vs 0 catalog entries

### Medium-term (Enhancement)

7. **Improve test isolation** for eggent module
8. **Add skill validation unit tests**
9. **Create integration test for Zera evolutionctl**

---

*Report generated by Antigravity Core Test Framework Validation*
