#!/bin/bash
# sync_vault.sh — синхронизирует docs/ в Obsidian vault
# Использование: bash scripts/sync_vault.sh [--watch] [--from-template]

set -e

VAULT_PATH="${VAULT_PATH:-$HOME/antigravity-vault}"
REPO_ROOT="$(cd "$(dirname "$0")/.." && pwd)"
TEMPLATE_VAULT="$REPO_ROOT/templates/obsidian-vault"

if [ -z "$VAULT_PATH" ]; then
  echo "ERROR: VAULT_PATH не задан. Установите переменную окружения."
  exit 1
fi

if [ "$1" = "--from-template" ]; then
  echo "🔮 Creating vault from template..."
  bash "$TEMPLATE_VAULT/scripts/setup_vault.sh"
  echo "✅ Vault created from template at $VAULT_PATH"
  echo "   Run again without --from-template to sync docs → vault"
  exit 0
fi

mkdir -p "$VAULT_PATH/knowledge/ki"
mkdir -p "$VAULT_PATH/knowledge/adr"
mkdir -p "$VAULT_PATH/knowledge/guides"
mkdir -p "$VAULT_PATH/memory/decisions"
mkdir -p "$VAULT_PATH/memory/patterns"
mkdir -p "$VAULT_PATH/memory/sessions"
mkdir -p "$VAULT_PATH/memory/archive"
mkdir -p "$VAULT_PATH/projects/antigravity-core"

rsync -av --delete \
  "$REPO_ROOT/docs/ki/" "$VAULT_PATH/knowledge/ki/"

rsync -av --delete \
  "$REPO_ROOT/docs/adr/" "$VAULT_PATH/knowledge/adr/"

rsync -av --delete \
  "$REPO_ROOT/docs/guides/" "$VAULT_PATH/knowledge/guides/"

# Экспорт build-library validated entries
if [ -d "$REPO_ROOT/.agent/memory/build-library/global/entries" ]; then
  rsync -av \
    "$REPO_ROOT/.agent/memory/build-library/global/entries/" \
    "$VAULT_PATH/memory/patterns/"
fi

echo "Vault синхронизирован: $VAULT_PATH"

if [ "$1" = "--watch" ]; then
  echo "Режим watch (fswatch)..."
  fswatch -o \
    "$REPO_ROOT/docs/ki" \
    "$REPO_ROOT/docs/adr" \
    "$REPO_ROOT/docs/guides" \
    | xargs -n1 -I{} bash "$0"
fi
