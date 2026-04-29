# KI: Zera Migration Pointer (2026-04-13)

## Decision
- Zera runtime/config/governance ownership moves from `antigravity-core` to dedicated repo ` /Users/user/zera `.
- `antigravity-core` keeps compatibility shims and integration checks only.

## Source of Truth
- New SoT: `/Users/user/zera`
- Legacy entrypoints in `antigravity-core/scripts/zera*` forward to the new repo via `ZERA_REPO_ROOT` (default `/Users/user/zera`).

## Validation
- External contract check: `python3 scripts/validation/check_zera_external_contract.py --json`
- Quality profile: `bash scripts/run_quality_checks.sh pre_commit`
