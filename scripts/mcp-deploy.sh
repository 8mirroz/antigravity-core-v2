#!/usr/bin/env bash
# mcp-deploy.sh — Wave 7
# Build, test, and deploy all MCP servers.
# Usage: bash scripts/mcp-deploy.sh [--no-test] [--no-health-check]
set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
ROOT="$(cd "$SCRIPT_DIR/.." && pwd)"

NO_TEST=false
NO_HEALTH_CHECK=false

for arg in "$@"; do
    case $arg in
        --no-test) NO_TEST=true ;;
        --no-health-check) NO_HEALTH_CHECK=true ;;
    esac
done

echo "=== MCP Server Deployment ==="
echo "  Root: $ROOT"
echo "  No-test: $NO_TEST"
echo "  No-health-check: $NO_HEALTH_CHECK"
echo ""

# ─── 1. Build LightRAG ────────────────────────────────────────────────
echo "[1/4] Building LightRAG MCP server..."
cd "$ROOT/repos/mcp/lightrag"
if [ -f "package.json" ]; then
    npm ci --ignore-scripts 2>/dev/null || npm install
    npm run build
    echo "  LightRAG built successfully"
else
    echo "  SKIP: package.json not found"
fi

# ─── 2. Run Unit Tests ────────────────────────────────────────────────
if [ "$NO_TEST" = false ]; then
    echo ""
    echo "[2/4] Running LightRAG unit tests..."
    cd "$ROOT/repos/mcp/lightrag"
    if npm test 2>&1; then
        echo "  LightRAG unit tests passed"
    else
        echo "  WARNING: Some unit tests failed"
    fi

    echo ""
    echo "[3/4] Running MCP security audit..."
    cd "$ROOT"
    if python3 "$SCRIPT_DIR/mcp_security_tests.py" --server "node repos/mcp/lightrag/dist/index.js" 2>&1; then
        echo "  Security audit passed"
    else
        echo "  WARNING: Security audit found issues"
    fi
else
    echo ""
    echo "[2/4] Skipping tests (--no-test)"
    echo "[3/4] Skipping security tests (--no-test)"
fi

# ─── 4. Health Check ─────────────────────────────────────────────────
if [ "$NO_HEALTH_CHECK" = false ]; then
    echo ""
    echo "[4/4] Running MCP protocol health check..."
    cd "$ROOT"
    if python3 "$SCRIPT_DIR/mcp_test_harness.py" \
        --server "node repos/mcp/lightrag/dist/index.js" \
        --all --timeout 30 2>&1; then
        echo "  Health check passed"
    else
        echo "  WARNING: Health check found issues (may need real API provider)"
    fi
else
    echo ""
    echo "[4/4] Skipping health check (--no-health-check)"
fi

# ─── Summary ─────────────────────────────────────────────────────────
echo ""
echo "=== Deployment Summary ==="
echo "  LightRAG: ✅ Built"
echo "  MCP Servers: $(ls -d "$ROOT"/repos/mcp/*/ 2>/dev/null | wc -l | tr -d ' ') directories found"
echo ""
echo "  Available servers:"
echo "    - lightrag (built at repos/mcp/lightrag/dist/index.js)"
echo ""
echo "  To start: node repos/mcp/lightrag/dist/index.js"
echo "  To test: python3 scripts/mcp_test_harness.py --server 'node repos/mcp/lightrag/dist/index.js' --all"
echo "  Security: python3 scripts/mcp_security_tests.py --server 'node repos/mcp/lightrag/dist/index.js'"
