#!/bin/bash
# sync-design-decisions.sh — Sync design decisions from Antigravity Core to Obsidian
# Run from anywhere — uses absolute paths

set -e

ANTIGRAVITY_ROOT="$HOME/antigravity-core"
VAULT_PATH="/Users/user/Documents/Obsidian Vault"

echo "🔄 Syncing design decisions to Obsidian vault..."
echo ""

if [ ! -d "$ANTIGRAVITY_ROOT" ]; then
  echo "❌ Antigravity Core not found at $ANTIGRAVITY_ROOT"
  exit 1
fi

bash "$ANTIGRAVITY_ROOT/repos/packages/memory-bridge/scripts/sync_all.sh"

echo ""
echo "📂 Notes saved to: $VAULT_PATH/knowledge/design-decisions/"
echo ""
echo "Done! Open Obsidian to see updated decisions."
