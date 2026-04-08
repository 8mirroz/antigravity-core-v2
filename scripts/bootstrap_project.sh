#!/bin/bash
# bootstrap_project.sh — Create a full project with design system + vault
# Usage: bash scripts/bootstrap_project.sh --name my-saas --bundle full

set -e

PROJECT_NAME=""
BUNDLE="full"
OUTPUT_DIR="."

while [[ $# -gt 0 ]]; do
  case $1 in
    --name|-n) PROJECT_NAME="$2"; shift 2;;
    --bundle|-b) BUNDLE="$2"; shift 2;;
    --output|-o) OUTPUT_DIR="$2"; shift 2;;
    --help|-h)
      echo "Usage: bootstrap_project.sh --name <name> [--bundle full|minimal|design|vault]"
      echo ""
      echo "Bundles:"
      echo "  full     — Next.js + design system + vault + MCP configs"
      echo "  minimal  — Next.js only"
      echo "  design   — Design system + components + hooks"
      echo "  vault    — Obsidian vault + MCP configs only"
      exit 0
      ;;
    *) echo "Unknown: $1"; exit 1;;
  esac
done

if [ -z "$PROJECT_NAME" ]; then
  echo "❌ --name is required"
  exit 1
fi

REPO_ROOT="$(cd "$(dirname "$0")/.." && pwd)"
PROJECT_DIR="$OUTPUT_DIR/$PROJECT_NAME"

echo "🚀 Bootstrapping project: $PROJECT_NAME"
echo "   Bundle: $BUNDLE"
echo "   Output: $PROJECT_DIR"
echo ""

mkdir -p "$PROJECT_DIR"

# Always include base files
cp -r "$REPO_ROOT/templates/nextjs/" "$PROJECT_DIR/app/" 2>/dev/null || true

if [ "$BUNDLE" = "full" ] || [ "$BUNDLE" = "design" ]; then
  echo "🎨 Installing design system..."
  mkdir -p "$PROJECT_DIR/design"
  cp -f "$REPO_ROOT/templates/design/base-theme.css" "$PROJECT_DIR/design/"
  cp -f "$REPO_ROOT/templates/design/utilities.css" "$PROJECT_DIR/design/"
  cp -f "$REPO_ROOT/templates/design/tailwind.theme.preset.ts" "$PROJECT_DIR/design/"
  cp -f "$REPO_ROOT/templates/design/components.ts" "$PROJECT_DIR/design/"
  cp -f "$REPO_ROOT/templates/design/hooks.ts" "$PROJECT_DIR/design/"
  mkdir -p "$PROJECT_DIR/design/scripts"
  cp -f "$REPO_ROOT/templates/design/scripts/token_generator.py" "$PROJECT_DIR/design/scripts/"
  echo "  ✅ Design system (tokens, components, hooks, CLI)"
fi

if [ "$BUNDLE" = "full" ] || [ "$BUNDLE" = "vault" ]; then
  echo "🔮 Setting up vault..."
  mkdir -p "$PROJECT_DIR/vault"
  cp -r "$REPO_ROOT/templates/obsidian-vault/"* "$PROJECT_DIR/vault/" 2>/dev/null || true
  echo "  ✅ Obsidian vault (templates, patterns, decisions, configs)"
fi

if [ "$BUNDLE" = "full" ]; then
  echo "⚙️  Configuring project..."
  
  # Create tailwind config with antigravity preset
  cat > "$PROJECT_DIR/tailwind.config.ts" << 'EOF'
import { antigravityThemePreset } from "./design/tailwind.theme.preset";
import type { Config } from "tailwindcss";

export default {
  presets: [antigravityThemePreset],
  content: [
    "./src/**/*.{ts,tsx}",
    "./app/**/*.{ts,tsx}",
    "./components/**/*.{ts,tsx}",
  ],
  darkMode: "class",
  plugins: [
    require("@tailwindcss/typography"),
    require("tailwindcss-animate"),
  ],
} satisfies Config;
EOF

  # Create .env
  cat > "$PROJECT_DIR/.env.example" << EOF
# Vault
VAULT_PATH=\$HOME/$PROJECT_NAME-vault
SMART_CONNECTIONS_MCP_PATH=\$HOME/smart-connections-mcp

# Design
DESIGN_SYSTEM_DATA_PATH=design/data
EOF

  # Create README
  cat > "$PROJECT_DIR/README.md" << EOF
# $PROJECT_NAME

## Quick Start

\`\`\`bash
# Install dependencies
npm install

# Set up environment
cp .env.example .env

# Set up vault
bash vault/scripts/setup_vault.sh --force

# Sync docs → vault
bash scripts/sync_vault.sh

# Run dev server
npm run dev
\`\`\`

## Design System

Design tokens: \`design/base-theme.css\`
Components: \`design/components.ts\`
Hooks: \`design/hooks.ts\`

## Vault

Open in Obsidian: \`obsidian open \$VAULT_PATH\`

Run health check: \`python3 vault/scripts/obsidian_health.py --check-mcp\`
EOF

  echo "  ✅ Configs (tailwind, env, README)"
fi

echo ""
echo "🎉 Project bootstrapped: $PROJECT_DIR"
echo ""
echo "📁 Structure:"
find "$PROJECT_DIR" -maxdepth 3 -type f -name "*.ts" -o -name "*.css" -o -name "*.md" -o -name "*.json" -o -name "*.py" -o -name "*.sh" | head -30 | sed 's|'"$PROJECT_DIR"'/|  |'
echo ""
