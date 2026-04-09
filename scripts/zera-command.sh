#!/usr/bin/env bash
set -euo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
AGENT_OS="$ROOT/repos/packages/agent-os"

cd "$AGENT_OS"
exec uv run python ../../../scripts/zera_command_runtime.py "$@"
