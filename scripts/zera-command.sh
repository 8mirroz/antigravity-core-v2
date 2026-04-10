#!/usr/bin/env bash
set -euo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
AGENT_OS="$ROOT/repos/packages/agent-os"

if [[ "${AG_SKIP_PREFLIGHT:-0}" != "1" ]]; then
  if [[ -x "$ROOT/scripts/system_health_check.sh" ]]; then
    "$ROOT/scripts/system_health_check.sh" --quick >/dev/null
  elif [[ -f "$ROOT/scripts/system_health_check.sh" ]]; then
    bash "$ROOT/scripts/system_health_check.sh" --quick >/dev/null
  fi
fi

cd "$AGENT_OS"
exec uv run python ../../../scripts/zera_command_runtime.py "$@"
