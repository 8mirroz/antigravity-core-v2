#!/usr/bin/env bash
set -euo pipefail

TARGET_ROOT="${ZERA_REPO_ROOT:-/Users/user/zera}"
TARGET_SCRIPT="$TARGET_ROOT/scripts/zera/zera-obsidian-integration.sh"

if [[ ! -f "$TARGET_SCRIPT" ]]; then
  echo "Zera runtime script not found: $TARGET_SCRIPT" >&2
  exit 2
fi

exec bash "$TARGET_SCRIPT" "$@"
