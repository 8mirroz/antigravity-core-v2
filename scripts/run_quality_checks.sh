#!/usr/bin/env bash
# Thin entrypoint for the reliability platform pre-commit profile.
set -euo pipefail

ROOT="$(git rev-parse --show-toplevel 2>/dev/null || cd "$(dirname "$0")/.." && pwd)"
MODE="${1:-pre-commit}"
AGENT_OS="$ROOT/repos/packages/agent-os"

cd "$ROOT"

if [[ "$MODE" == "--quick" || "$MODE" == "quick" ]]; then
  MODE="local_quick"
fi

case "$MODE" in
  pre-commit|local_quick|ci_required|nightly|all_non_benchmark)
    ;;
  *)
    echo "Unknown reliability profile: $MODE" >&2
    echo "Allowed: pre-commit, local_quick, ci_required, nightly, all_non_benchmark" >&2
    exit 2
    ;;
esac

exec bash -lc "cd \"$AGENT_OS\" && uv run python ../../../scripts/reliability_orchestrator.py run --profile \"$MODE\""
