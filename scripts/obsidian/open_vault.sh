#!/bin/bash
# open_vault.sh — opens the unified vault in Obsidian
# Usage: bash scripts/obsidian/open_vault.sh

REPO_ROOT="$(cd "$(dirname "$0")/../.." && pwd)"
VAULT_PATH="${VAULT_PATH:-$REPO_ROOT/vault}"

echo "🌌 Opening Antigravity Core Vault in Obsidian..."
echo "   Vault: $VAULT_PATH"

open -a "Obsidian.app" "$VAULT_PATH" 2>/dev/null || {
  echo "⚠️  Obsidian.app not found. Opening with default app..."
  open "$VAULT_PATH"
}
