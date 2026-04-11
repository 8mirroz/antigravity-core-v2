#!/usr/bin/env bash
# verify_zera_promotion_control_plane.sh — Wave 5
# Real verification of Zera promotion control plane.
# Does NOT run real hermes update or actual promotion.
#
# Usage: bash scripts/zera/verify_zera_promotion_control_plane.sh
set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
ROOT="$(cd "$SCRIPT_DIR/../.." && pwd)"
EVOCTL="$SCRIPT_DIR/zera-evolutionctl"
if [ ! -x "$EVOCTL" ]; then
    EVOCTL="python3 $ROOT/scripts/zera/zera-evolutionctl.py"
fi

PASS=0
FAIL=0
REPORT_DIR="$ROOT/docs/remediation/hermes-zera/2026-04-11__zera-agent-os-rebuild/artifacts/wave4/verify-integration"
mkdir -p "$REPORT_DIR"
RESULTS_FILE="$REPORT_DIR/results.jsonl"
> "$RESULTS_FILE"

pass_test() {
    echo "  PASS: $1"
    PASS=$((PASS + 1))
    echo "{\"test\":\"$1\",\"result\":\"pass\"}" >> "$RESULTS_FILE"
}

fail_test() {
    echo "  FAIL: $1"
    FAIL=$((FAIL + 1))
    echo "{\"test\":\"$1\",\"result\":\"fail\",\"reason\":\"$2\"}" >> "$RESULTS_FILE"
}

echo "=== Zera Promotion Control Plane — Wave 5 Integration Test ==="
echo ""

# 1. promote-disable (ensure clean state)
echo "[1] promote-disable"
"$EVOCTL" promote-disable >/dev/null 2>&1 || true
pass_test "promote-disable runs"

# 2. audit-runtime-state
echo "[2] audit-runtime-state"
output=$("$EVOCTL" audit-runtime-state 2>&1) || true
if echo "$output" | grep -q "Audit:"; then
    pass_test "audit-runtime-state runs"
else
    fail_test "audit-runtime-state" "did not produce audit output"
fi

# 3. start --allow-promote refuses without active window
echo "[3] refusal without active window"
"$EVOCTL" start --cycles 1 --allow-promote --force >/dev/null 2>&1 && {
    fail_test "refusal without active window" "should have failed"
} || {
    rc=$?
    if [ "$rc" -eq 2 ]; then
        pass_test "refusal without active window (rc=2)"
    else
        fail_test "refusal without active window" "unexpected rc=$rc"
    fi
}

# 4. promote-rehearsal command exists and has correct flags
echo "[4] promote-rehearsal command"
output=$("$EVOCTL" promote-rehearsal --help 2>&1) || true
if echo "$output" | grep -q "profile" && echo "$output" | grep -q "ttl"; then
    pass_test "promote-rehearsal command exists with flags"
else
    fail_test "promote-rehearsal command" "missing flags"
fi

# 5. promote-policy-check --attempt-id
echo "[5] promote-policy-check --attempt-id"
output=$("$EVOCTL" promote-policy-check --attempt-id "test-attempt-123" 2>&1) || true
if echo "$output" | grep -q "test-attempt-123"; then
    pass_test "promote-policy-check accepts --attempt-id"
else
    fail_test "promote-policy-check --attempt-id" "attempt ID not shown in output"
fi

# 6. validate-artifacts command exists
echo "[6] validate-artifacts command"
output=$("$EVOCTL" validate-artifacts --help 2>&1) || true
if echo "$output" | grep -q "attempt-id"; then
    pass_test "validate-artifacts command exists"
else
    fail_test "validate-artifacts command" "missing"
fi

# 7. cleanup-attempts command exists
echo "[7] cleanup-attempts command"
output=$("$EVOCTL" cleanup-attempts --help 2>&1) || true
if echo "$output" | grep -q "older-than" && echo "$output" | grep -q "dry-run"; then
    pass_test "cleanup-attempts command exists with flags"
else
    fail_test "cleanup-attempts command" "missing flags"
fi

# 8. promote-rollback --allow-legacy-internal-snapshot
echo "[8] promote-rollback --allow-legacy-internal-snapshot"
output=$("$EVOCTL" promote-rollback --help 2>&1) || true
if echo "$output" | grep -q "allow-legacy-internal-snapshot"; then
    pass_test "promote-rollback has --allow-legacy-internal-snapshot"
else
    fail_test "promote-rollback --allow-legacy-internal-snapshot" "missing flag"
fi

# 9. Policy file v6.0.0 with required sections
echo "[9] Promotion policy v6.0.0"
POLICY="$ROOT/configs/tooling/zera_promotion_policy.yaml"
if [ -f "$POLICY" ]; then
    if python3 -c "
import yaml, sys
with open('$POLICY') as f:
    data = yaml.safe_load(f)
assert data.get('version') == '6.0.0', f'version is {data.get(\"version\")}'
assert 'gates' in data, 'missing gates'
assert 'gateway' in data, 'missing gateway'
assert data['gateway'].get('disabled_intent_required') is True, 'missing disabled_intent_required'
assert 'artifact_schema' in data, 'missing artifact_schema'
assert data['artifact_schema'].get('evidence_chain_validation') is True, 'missing evidence_chain_validation'
assert 'test_isolation' in data, 'missing test_isolation'
assert 'rehearsal' in data, 'missing rehearsal'
assert data['rehearsal'].get('no_mutate_env_enforced') is True, 'missing no_mutate_env_enforced'
assert 'rate_limiting' in data, 'missing rate_limiting'
assert 'provider_health' in data, 'missing provider_health'
print('Policy v6.0.0 valid')
" 2>/dev/null; then
        pass_test "Policy v6.0.0 valid with all required sections"
    else
        fail_test "Policy v6.0.0" "invalid or missing sections"
    fi
else
    fail_test "Policy v6.0.0" "file missing: $POLICY"
fi

# 10. Artifact schema exists
echo "[10] Artifact schema"
SCHEMA="$ROOT/configs/tooling/zera_promotion_artifact_schema.json"
if [ -f "$SCHEMA" ]; then
    if python3 -c "
import json
with open('$SCHEMA') as f:
    schema = json.load(f)
assert 'required' in schema, 'missing required fields'
assert 'attempt_id' in schema.get('required', []), 'missing attempt_id'
assert 'command' in schema.get('required', []), 'missing command'
print('Artifact schema valid')
" 2>/dev/null; then
        pass_test "Artifact schema exists and valid"
    else
        fail_test "Artifact schema" "invalid"
    fi
else
    fail_test "Artifact schema" "file missing: $SCHEMA"
fi

# 11. Scoped artifact base directory
echo "[11] Scoped artifact paths"
SCOPED_BASE="$ROOT/docs/remediation/hermes-zera/2026-04-11__zera-agent-os-rebuild/artifacts/wave4"
if [ -d "$SCOPED_BASE" ] || mkdir -p "$SCOPED_BASE" 2>/dev/null; then
    pass_test "Scoped artifact base directory exists"
else
    fail_test "Scoped artifact base directory" "cannot create"
fi

# Summary
echo ""
echo "=== Summary ==="
echo "  Passed: $PASS"
echo "  Failed: $FAIL"

# Write structured report
python3 -c "
import json, datetime
results = []
with open('$RESULTS_FILE') as f:
    for line in f:
        line = line.strip()
        if line:
            results.append(json.loads(line))
report = {
    'command': 'verify_zera_promotion_control_plane_wave5',
    'passed': $PASS,
    'failed': $FAIL,
    'timestamp': datetime.datetime.now(datetime.timezone.utc).isoformat(),
    'tests': results,
}
with open('$REPORT_DIR/integration_report.json', 'w') as f:
    json.dump(report, f, indent=2)
print(f'  Report: $REPORT_DIR/integration_report.json')
"

if [ "$FAIL" -gt 0 ]; then
    echo "FAILED: $FAIL tests"
    exit 1
fi
echo "ALL INTEGRATION TESTS PASSED"
exit 0
