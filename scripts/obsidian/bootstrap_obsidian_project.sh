#!/usr/bin/env bash
# Initialize Obsidian project memory from the current repo/workdir.

set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
PROJECT_ROOT="$(dirname "$SCRIPT_DIR")"

TARGET_DIR="${1:-$PWD}"
TARGET_DIR="$(cd "$TARGET_DIR" && pwd)"

PROJECT_NAME="${PROJECT_NAME:-$(basename "$TARGET_DIR")}"
PROJECT_TITLE="${PROJECT_TITLE:-$PROJECT_NAME}"
PROJECT_GOAL="${PROJECT_GOAL:-TBD}"
PROJECT_USERS="${PROJECT_USERS:-TBD}"
PROJECT_SCOPE="${PROJECT_SCOPE:-TBD}"
PROJECT_CONSTRAINTS="${PROJECT_CONSTRAINTS:-TBD}"
PROJECT_STAGE="${PROJECT_STAGE:-discovery}"
PROJECT_STATUS="${PROJECT_STATUS:-initialized}"

python3 "$PROJECT_ROOT/scripts/obsidian_project.py" init \
  --project-name "$PROJECT_NAME" \
  --project-title "$PROJECT_TITLE" \
  --project-root "$TARGET_DIR" \
  --goal "$PROJECT_GOAL" \
  --users "$PROJECT_USERS" \
  --scope "$PROJECT_SCOPE" \
  --constraints "$PROJECT_CONSTRAINTS" \
  --stage "$PROJECT_STAGE" \
  --status "$PROJECT_STATUS"
