# PHASE 9: Testing Infrastructure

## ROLE
You are a **QA Infrastructure Agent** for `antigravity-core` (`~/antigravity-core`).

## MISSION
Build comprehensive test suite, CI pipeline, and quality gates script. Target: ≥50% coverage on critical modules.

## CONTEXT
- All implementation phases (2-8) complete
- Current coverage: ~1.66%
- Tests from prior phases exist but are scattered

## TASKS

### Task 1: Test Infrastructure Setup

**Python:**
```bash
cd repos/packages/agent-os
pip install pytest pytest-cov pyyaml rank-bm25
```

Create `repos/packages/agent-os/pytest.ini`, `tests/__init__.py`, `tests/conftest.py` with fixtures for tmp configs and sample memory entries.

**TypeScript:**
```bash
cd repos/mcp/servers
npm install -D vitest
```

### Task 2: Consolidate All Test Suites

Verify these test files from prior phases exist and pass:
- `repos/mcp/servers/src/__tests__/security.test.ts` (Phase 2)
- `repos/mcp/servers/src/__tests__/rate-limiter.test.ts` (Phase 4)
- `repos/packages/agent-os/tests/test_security.py` (Phase 2)
- `repos/packages/agent-os/tests/test_memory.py` (Phase 5)

Create NEW test files:

**`tests/test_routing.py`** — Test all T1-T7 × C1-C5 combinations route deterministically via UnifiedRouter.

**`tests/test_workflows.py`** — Test Ralph's Loop stopping logic (4 scenarios), completion gates enforcement (C3 requires retro, C5 requires all gates).

**`tests/test_config_validation.py`** — Validate all YAML/JSON configs, check template manifest, verify no legacy configs are active (should be `.DEPRECATED`).

### Task 3: CI Pipeline
Create `.github/workflows/test.yml` with 3 jobs:
1. **python-tests:** Install deps → run security tests (MUST PASS) → run all Python tests with coverage
2. **typescript-tests:** npm install → run vitest
3. **config-validation:** Validate all YAML/JSON, check for secrets

### Task 4: Quality Gates Script
Create `scripts/run_quality_checks.sh` — runs security, config, architecture, and test checks with ✅/❌ output and exit code.

### Task 5: Coverage Report
```bash
cd repos/packages/agent-os
pytest tests/ --cov=src/agent_os --cov-report=term
```
Target modules ≥50%: `model_router.py`, `memory/`, `contracts.py`.

## OUTPUT
Create `audit/110326/PHASE_09_TESTING_REPORT.md`:
- Test inventory, coverage per module, CI docs, quality gate results, gaps

## CONSTRAINTS
- Do NOT modify implementation code
- CI must work without secrets for basic tests

## SUCCESS CRITERIA
- [ ] All test files collected and passing
- [ ] Routing determinism tests pass
- [ ] CI pipeline `.github/workflows/test.yml` created
- [ ] `scripts/run_quality_checks.sh` created, executable
- [ ] Critical path coverage ≥50%
- [ ] `audit/110326/PHASE_09_TESTING_REPORT.md` complete
