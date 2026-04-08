#!/bin/bash
# setup_vault.sh — Initialize Obsidian vault from template
# Usage: bash templates/obsidian-vault/scripts/setup_vault.sh [--force]

set -e

VAULT_PATH="${VAULT_PATH:-$HOME/antigravity-vault}"
TEMPLATE_ROOT="$(cd "$(dirname "$0")/.." && pwd)"
FORCE=false

if [ "$1" = "--force" ]; then
  FORCE=true
fi

echo "🔮 Antigravity Vault Setup"
echo "==========================="
echo "Vault path: $VAULT_PATH"
echo "Template:   $TEMPLATE_ROOT"
echo ""

if [ -d "$VAULT_PATH" ] && [ "$FORCE" = false ]; then
  echo "⚠️  Vault already exists at $VAULT_PATH"
  echo "   Use --force to overwrite"
  exit 1
fi

echo "📁 Creating vault structure..."
mkdir -p "$VAULT_PATH/.obsidian/templates"
mkdir -p "$VAULT_PATH/knowledge/design/decisions"
mkdir -p "$VAULT_PATH/knowledge/design/tokens"
mkdir -p "$VAULT_PATH/knowledge/ki"
mkdir -p "$VAULT_PATH/knowledge/adr"
mkdir -p "$VAULT_PATH/knowledge/guides"
mkdir -p "$VAULT_PATH/knowledge/prompt-cases/nano-banana-2/cases"
mkdir -p "$VAULT_PATH/knowledge/prompt-cases/nano-banana-2/taxonomies"
mkdir -p "$VAULT_PATH/memory/decisions"
mkdir -p "$VAULT_PATH/memory/patterns"
mkdir -p "$VAULT_PATH/memory/sessions"
mkdir -p "$VAULT_PATH/memory/archive"
mkdir -p "$VAULT_PATH/projects/antigravity-core/sessions"

echo "📋 Copying plugin configs..."
cp -f "$TEMPLATE_ROOT/.obsidian/app.json" "$VAULT_PATH/.obsidian/app.json"
cp -f "$TEMPLATE_ROOT/.obsidian/community-plugins.json" "$VAULT_PATH/.obsidian/community-plugins.json"
cp -f "$TEMPLATE_ROOT/.obsidian/plugins-config.json" "$VAULT_PATH/.obsidian/plugins-config.json"

echo "📝 Copying templates..."
cp -f "$TEMPLATE_ROOT/.obsidian/templates/"*.md "$VAULT_PATH/.obsidian/templates/"
cp -f "$TEMPLATE_ROOT/.obsidian/dataview-queries.md" "$VAULT_PATH/.obsidian/dataview-queries.md"

echo "📚 Copying knowledge base..."
cp -f "$TEMPLATE_ROOT/README.md" "$VAULT_PATH/README.md"
cp -f "$TEMPLATE_ROOT/knowledge/INDEX.md" "$VAULT_PATH/knowledge/INDEX.md"
cp -f "$TEMPLATE_ROOT/knowledge/design/MASTER.md" "$VAULT_PATH/knowledge/design/MASTER.md"
cp -f "$TEMPLATE_ROOT/knowledge/design/INDEX.md" "$VAULT_PATH/knowledge/design/INDEX.md"
cp -f "$TEMPLATE_ROOT/knowledge/prompt-cases/nano-banana-2/index.md" "$VAULT_PATH/knowledge/prompt-cases/nano-banana-2/index.md"

if [ -f "$TEMPLATE_ROOT/knowledge/design/evolution.canvas" ]; then
  cp -f "$TEMPLATE_ROOT/knowledge/design/evolution.canvas" "$VAULT_PATH/knowledge/design/evolution.canvas"
fi

echo "🧠 Copying memory patterns..."
cp -f "$TEMPLATE_ROOT/memory/patterns/"*.md "$VAULT_PATH/memory/patterns/" 2>/dev/null || true
cp -f "$TEMPLATE_ROOT/memory/INDEX.md" "$VAULT_PATH/memory/INDEX.md"

echo "📋 Copying decisions..."
cp -f "$TEMPLATE_ROOT/memory/decisions/"*.md "$VAULT_PATH/memory/decisions/" 2>/dev/null || true

echo "📊 Copying project context..."
cp -f "$TEMPLATE_ROOT/projects/antigravity-core/"*.md "$VAULT_PATH/projects/antigravity-core/" 2>/dev/null || true

echo ""
echo "✅ Vault created at: $VAULT_PATH"
echo ""
echo "📊 Vault contents:"
echo "  Templates:          $(ls "$VAULT_PATH/.obsidian/templates/"*.md 2>/dev/null | wc -l | tr -d ' ')"
echo "  Patterns:           $(ls "$VAULT_PATH/memory/patterns/"*.md 2>/dev/null | wc -l | tr -d ' ')"
echo "  Decisions:          $(ls "$VAULT_PATH/memory/decisions/"*.md 2>/dev/null | wc -l | tr -d ' ')"
echo "  Knowledge files:    $(find "$VAULT_PATH/knowledge/" -name "*.md" 2>/dev/null | wc -l | tr -d ' ')"
echo ""
echo "🔗 Next steps:"
echo "  1. Open vault in Obsidian: obsidian open '$VAULT_PATH'"
echo "  2. Install community plugins (Smart Connections, Templater, Dataview)"
echo "  3. Run sync_vault.sh to sync docs → vault"
echo "  4. Import prompt cases: python3 scripts/import_visual_prompt_cases.py --vault '$VAULT_PATH' --limit 30"
echo "  5. Generate design system: python3 templates/design/scripts/token_generator.py generate --style glassmorphism"
echo ""
