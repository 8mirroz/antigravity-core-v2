#!/usr/bin/env bash
# Install local Antigravity Claude command templates into a target project.
set -euo pipefail

usage() {
  cat <<USAGE
Usage: bash scripts/install_claude_templates.sh [--target <path>] [--force]

Options:
  --target <path>  Target project root (default: current directory)
  --force          Overwrite existing files (creates .bak.<timestamp>)
USAGE
}

TARGET="."
FORCE="false"

while [[ $# -gt 0 ]]; do
  case "$1" in
    --target)
      TARGET="${2:-}"
      shift 2
      ;;
    --force)
      FORCE="true"
      shift
      ;;
    -h|--help)
      usage
      exit 0
      ;;
    *)
      echo "Unknown argument: $1" >&2
      usage
      exit 1
      ;;
  esac
done

SCRIPT_DIR="$(cd "$(dirname "$0")" && pwd)"
REPO_ROOT="$(cd "$SCRIPT_DIR/../.." && pwd)"
SOURCE_DIR="$REPO_ROOT/templates/claude-code"
TARGET_ROOT="$(cd "$TARGET" && pwd)"
TARGET_CLAUDE_DIR="$TARGET_ROOT/.claude"
TARGET_COMMANDS_DIR="$TARGET_CLAUDE_DIR/commands"
TIMESTAMP="$(date +%Y%m%d%H%M%S)"

if [[ ! -d "$SOURCE_DIR/commands" ]]; then
  echo "Missing source templates: $SOURCE_DIR/commands" >&2
  exit 1
fi

mkdir -p "$TARGET_COMMANDS_DIR"

installed=0
skipped=0
overwritten=0

install_file() {
  local src="$1"
  local dst="$2"

  if [[ -f "$dst" ]]; then
    if [[ "$FORCE" == "true" ]]; then
      cp "$dst" "$dst.bak.$TIMESTAMP"
      cp "$src" "$dst"
      overwritten=$((overwritten + 1))
      echo "OVERWRITE  $dst"
    else
      skipped=$((skipped + 1))
      echo "SKIP       $dst"
    fi
  else
    cp "$src" "$dst"
    installed=$((installed + 1))
    echo "INSTALL    $dst"
  fi
}

for src in "$SOURCE_DIR"/commands/*.md; do
  base="$(basename "$src")"
  install_file "$src" "$TARGET_COMMANDS_DIR/$base"
done

install_file "$SOURCE_DIR/settings.template.json" "$TARGET_CLAUDE_DIR/settings.json"

echo
printf "Installed: %d\n" "$installed"
printf "Overwritten: %d\n" "$overwritten"
printf "Skipped: %d\n" "$skipped"
printf "Target: %s\n" "$TARGET_ROOT"
