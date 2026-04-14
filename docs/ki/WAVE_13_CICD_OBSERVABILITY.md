# Wave 13 — CI/CD + Observability + Self-Healing

**Date:** 2026-04-12
**Status:** Implemented
**Scope:** Complete observability and automation stack

## Summary

Wave 13 закрыла последние gaps: metrics module, alert rules, health checks, CI/CD pipeline, self-healing remediation.

## New Components

### 1. Metrics Module
**File:** `repos/packages/agent-os/src/agent_os/metrics.py` (200 lines)

Collects metrics for:
- Promotion attempts (success rate, TTL, scope)
- Memory store (entries, duplicates, invalid JSON)
- Test suite health (file count, line count)
- Role contract compliance (valid/invalid rate)
- Workflow integrity (valid/invalid rate)

```bash
# Collect all metrics
python3 repos/packages/agent-os/src/agent_os/metrics.py

# Save report
python3 repos/packages/agent-os/src/agent_os/metrics.py --report
```

### 2. Alert Rules
**File:** `configs/orchestrator/alert_rules.yaml` (90 lines)

Defines 12 alert rules across 6 categories:
- Promotion (expired window, policy failed, rate limit)
- MCP (handshake failed, security issue)
- Agent OS (collection errors, pass rate low)
- Role contracts (invalid contracts)
- Workflows (invalid workflows)
- Memory (duplicate IDs, invalid JSON)
- Runtime (orphan process, unsafe snapshot, kill switch)

### 3. Health Checks
**File:** `configs/orchestrator/health_checks.yaml` (100 lines)

Defines 10 periodic health checks:
- Zera promotion status (every 5 min)
- Zera runtime audit (every 5 min)
- Zera integration tests (every 30 min)
- MCP LightRAG handshake (every 15 min)
- MCP security audit (every 60 min)
- Agent OS collection check (every 30 min)
- Agent OS unit tests (every 30 min)
- Role contract compliance (every 60 min)
- Workflow integrity (every 60 min)
- Memory quality (every 60 min)
- Metrics collection (every 15 min)

### 4. GitHub Actions CI
**File:** `.github/workflows/ci.yaml` (110 lines)

8 CI jobs:
1. `zera-unit-tests` — 28 unit tests
2. `zera-integration` — 15 integration tests
3. `agent-os-tests` — collection error check
4. `role-contracts` — compliance check
5. `workflow-integrity` — workflow check
6. `memory-quality` — memory check
7. `syntax-check` — Python syntax validation
8. `yaml-validation` — YAML validation

Triggers: push, PR, scheduled every 6 hours.

### 5. Self-Healing Remediation
**File:** `scripts/self_healing_remediation.py` (280 lines)

Auto-remediates:
- Orphan evolution processes (dead PID cleanup)
- Expired promotion windows (auto-disable)
- Stale kill switches (>24h old)
- Missing directories (auto-create)
- Stale artifacts (>30 days old)

```bash
# Dry run — show issues without fixing
python3 scripts/self_healing_remediation.py --dry-run

# Auto-fix all auto-fixable issues
python3 scripts/self_healing_remediation.py --auto

# Only report critical issues
python3 scripts/self_healing_remediation.py --min-severity critical
```

## Policy v13.0.0

New sections added:
- `observability` — metrics module, alert rules, health checks required
- `ci_cd` — GitHub Actions workflow with 8 required jobs
- `self_healing` — remediation engine required

## Commands Quick Reference

```bash
# Metrics
python3 repos/packages/agent-os/src/agent_os/metrics.py --report

# Self-healing
python3 scripts/self_healing_remediation.py --dry-run
python3 scripts/self_healing_remediation.py --auto

# Full verification
bash scripts/zera/verify_zera_promotion_control_plane.sh

# Individual checks
python3 scripts/role_contract_checker.py
python3 scripts/workflow_and_memory_checker.py
```

## Complete Wave Inventory (Waves 2-13)

| Wave | Focus | Key Deliverables | Status |
|------|-------|-----------------|--------|
| 2 | Shadow Upgrade + Controlled Promote | shadow-*, promote-*, gateway-check | ✅ |
| 3 | Hardening | TTL enforcement, snapshot outside zera, fail-closed | ✅ |
| 4 | Evidence Binding | attempt_id, scoped artifacts, rehearsal | ✅ |
| 5 | Hermetic Tests | Artifact schema, runtime audit, cleanup | ✅ |
| 6 | Production-Grade | No-mutate env, session binding, rate limiting | ✅ |
| 7 | MCP Integrity | Test harness, security audit, deploy workflow | ✅ |
| 8 | Agent OS Runtime | 5→0 collection errors, Python 3.9 compat | ✅ |
| 9 | Role Contracts | Compliance checker, 7/7 valid | ✅ |
| 10 | Workflow Integrity | 30/30 workflows valid | ✅ |
| 11 | Memory Quality | 2711 entries, 0 dups, 0 invalid JSON | ✅ |
| 12 | Observability | Structured logging configured | ✅ |
| 13 | CI/CD + Self-Healing | Metrics, alerts, health checks, CI, remediation | ✅ |
