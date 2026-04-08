#!/usr/bin/env bash
# Quality Gates Script — Run all quality checks with pass/fail reporting.
set -euo pipefail

AGENT_OS="repos/packages/agent-os"
PASS=0
FAIL=0
MODE="${1:-full}"

run_check() {
    local label="$1"
    shift
    printf "\n=== %s ===\n" "$label"
    if "$@"; then
        printf "  ✅ %s PASSED\n" "$label"
        ((PASS+=1))
    else
        printf "  ❌ %s FAILED\n" "$label"
        ((FAIL+=1))
    fi
}

cd "$(git rev-parse --show-toplevel 2>/dev/null || dirname "$0"/..)"

if [[ "$MODE" == "--quick" || "$MODE" == "quick" ]]; then
    run_check "CLI Tools Config JSON" \
        bash -lc "jq . configs/tooling/cli_tools.json >/dev/null"

    run_check "MCP Profiles JSON" \
        bash -lc "jq . configs/tooling/mcp_profiles.json >/dev/null"

    run_check "Shell Scripts Syntax" \
        bash -lc "bash -n scripts/cli_tools_check.sh && bash -n scripts/run_quality_checks.sh"
else
    run_check "Security Tests (Python)" \
        python -m pytest "$AGENT_OS/tests/test_security.py" -v

    run_check "Config Validation" \
        python -m pytest "$AGENT_OS/tests/test_config_validation.py" -v

    run_check "Architecture Tests (Routing)" \
        python -m pytest "$AGENT_OS/tests/test_routing.py" -v

    run_check "Full Python Test Suite" \
        python -m pytest "$AGENT_OS/tests/" --cov="$AGENT_OS/src/agent_os" --cov-report=term -v
fi

printf "\n========================================\n"
printf "Results: %d passed, %d failed\n" "$PASS" "$FAIL"
printf "========================================\n"

if [ "$FAIL" -gt 0 ]; then
    exit 1
fi
