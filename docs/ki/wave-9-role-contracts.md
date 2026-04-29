# Wave 9 — Role Contract Enforcement

**Date:** 2026-04-12
**Status:** Implemented
**Scope:** 7 role contracts, compliance checker

## Summary

Wave 9 создала автоматический чекер соответствия role contracts и исправила 3 контракта, которые не проходили валидацию.

## Problem

7 YAML role contracts определяли responsibilities, forbidden actions, escalation paths, allowed tools.
Но 3 из 7 не имели `allowed_tools` — критическое поле для enforcement.

## Solution

### Role Contract Compliance Checker

`scripts/role_contract_checker.py` (310 lines) validates:

| Check | Description |
|-------|-------------|
| Required fields | role, version, complexity_scope, responsibilities, forbidden_from, escalation_path, allowed_tools, quality_gates |
| Version format | X.Y numeric |
| Complexity scope | Only C1-C5 valid |
| Responsibilities | Non-empty, minimum 2 |
| Escalation target | Must exist in VALID_ESCALATION_ROLES |
| Handoff triggers | Valid target, has condition |
| Allowed tools | Policy defined (safe-edit, full, read-only) |
| Quality gates | Non-empty |
| Cross-contract | Escalation targets must have contract files |
| Version consistency | Warns if major versions differ |

### Fixed Contracts

| Contract | Issue | Fix |
|----------|-------|-----|
| `architect.yaml` | Missing `allowed_tools` | Added safe-edit policy with 5 explicit tools |
| `council.yaml` | Missing `allowed_tools` | Added full policy with 8 explicit tools |
| `design_lead.yaml` | Missing `allowed_tools` | Added safe-edit policy with 6 explicit tools |

## Results

| Metric | Before | After |
|--------|--------|-------|
| Valid contracts | 4/7 | **7/7** ✅ |
| Errors | 7 | **0** ✅ |
| Warnings | 3 | 2 (user escalation — expected) |

## Commands

```bash
# Check all contracts
python3 scripts/role_contract_checker.py

# JSON output
python3 scripts/role_contract_checker.py --json

# Custom directory
python3 scripts/role_contract_checker.py --contracts configs/orchestrator/role_contracts/
```
