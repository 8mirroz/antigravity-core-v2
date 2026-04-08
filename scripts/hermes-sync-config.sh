#!/bin/bash
# ============================================
# Hermes ↔ Antigravity Core Integration
# Copies all relevant configs from Antigravity Core → Hermes
# Usage: bash scripts/hermes-sync-config.sh [--dry-run]
# ============================================

set -e

PROJECT="/Users/user/antigravity-core-v5-refactor"
HERMES_ENV="$HOME/.hermes/.env"
HERMES_CONFIG="$HOME/.hermes/config.yaml"
DRY_RUN=false

if [ "$1" = "--dry-run" ]; then
    DRY_RUN=true
    echo "🔍 DRY RUN — no changes will be made"
fi

log() { echo -e "\033[0;34m[SYNC]\033[0m $1"; }
ok()  { echo -e "\033[0;32m[OK]\033[0m   $1"; }
warn(){ echo -e "\033[1;33m[WARN]\033[0m $1"; }

# ============================================
# 1. Sync API Keys from Antigravity .env → Hermes .env
# ============================================
sync_api_keys() {
    log "Syncing API keys from Antigravity Core → Hermes"
    
    if [ -f "$PROJECT/.env" ]; then
        # Keys to sync (only those that exist in both systems)
        local keys=(
            "OPENROUTER_API_KEY"
            "GEMINI_API_KEY"
            "GROQ_API_KEY"
            "CLOUDFLARE_API_TOKEN"
            "HF_TOKEN"
            "GITHUB_PERSONAL_ACCESS_TOKEN"
            "CONTEXT7_API_KEY"
            "PERPLEXITY_API_KEY"
            "SUPABASE_ACCESS_TOKEN"
            "STITCH_API_KEY"
            "QDRANT_API_KEY"
            "COMPOSIO_API_KEY"
            "MAGIC_API_KEY"
            "EXA_API_KEY"
            "TAVILY_API_KEY"
            "FIRECRAWL_API_KEY"
            "FAL_KEY"
            "MEMU_API_KEY"
        )
        
        for key in "${keys[@]}"; do
            value=$(grep "^${key}=" "$PROJECT/.env" 2>/dev/null | head -1 | cut -d'=' -f2-)
            if [ -n "$value" ] && [ "$value" != "" ]; then
                # Check if already in Hermes .env
                current=$(grep "^${key}=" "$HERMES_ENV" 2>/dev/null | head -1 | cut -d'=' -f2-)
                if [ "$current" != "$value" ]; then
                    if [ "$DRY_RUN" = true ]; then
                        warn "[DRY RUN] Would update $key"
                    else
                        # Update or add
                        if grep -q "^${key}=" "$HERMES_ENV" 2>/dev/null; then
                            sed -i '' "s|^${key}=.*|${key}=${value}|" "$HERMES_ENV"
                        else
                            echo "${key}=${value}" >> "$HERMES_ENV"
                        fi
                        ok "Synced $key"
                    fi
                fi
            fi
        done
    else
        warn "No .env found in Antigravity Core project"
        warn "Using environment variables as fallback"
        
        # Use env vars directly
        if [ -n "$OPENROUTER_API_KEY" ]; then
            if [ "$DRY_RUN" = false ]; then
                if ! grep -q "^OPENROUTER_API_KEY=" "$HERMES_ENV" 2>/dev/null; then
                    echo "OPENROUTER_API_KEY=${OPENROUTER_API_KEY}" >> "$HERMES_ENV"
                    ok "OPENROUTER_API_KEY from environment"
                fi
            fi
        fi
    fi
}

# ============================================
# 2. Sync Skills
# ============================================
sync_skills() {
    log "Syncing skills from Antigravity Core → Hermes"
    
    mkdir -p "$HOME/.hermes/skills/antigravity"
    local count=0
    
    # Superpowers
    for skill_dir in "$PROJECT"/configs/skills/superpowers/*/; do
        skill_name=$(basename "$skill_dir")
        if [ -f "$skill_dir/SKILL.md" ]; then
            if [ "$DRY_RUN" = false ]; then
                cp "$skill_dir/SKILL.md" "$HOME/.hermes/skills/antigravity/${skill_name}.md" 2>/dev/null
            fi
            ok "skill: $skill_name"
            ((count++))
        fi
    done
    
    # Domain skills
    for skill_dir in "$PROJECT"/configs/skills/*/; do
        skill_name=$(basename "$skill_dir")
        if [ -f "$skill_dir/SKILL.md" ] && [[ ! "$skill_name" =~ ^(superpowers|packs|zera-) ]]; then
            if [ "$DRY_RUN" = false ]; then
                cp "$skill_dir/SKILL.md" "$HOME/.hermes/skills/antigravity/${skill_name}.md" 2>/dev/null
            fi
            ok "domain: $skill_name"
            ((count++))
        fi
    done
    
    ok "$count skills synced"
}

# ============================================
# 3. Sync MCP Server configs
# ============================================
sync_mcp_configs() {
    log "Checking MCP server configurations"
    
    if [ -f "$PROJECT/configs/tooling/mcp_profiles.json" ]; then
        # Parse and display MCP servers
        local servers=$(python3 -c "
import json
data = json.load(open('$PROJECT/configs/tooling/mcp_profiles.json'))
servers = data.get('servers', {})
for name, cfg in servers.items():
    cmd = cfg.get('command', 'N/A')
    args = cfg.get('args', [])
    print(f'  {name}: {cmd} {\" \".join(args)}')
" 2>/dev/null)
        
        if [ -n "$servers" ]; then
            ok "MCP servers in Antigravity Core:"
            echo "$servers"
        else
            warn "No MCP servers found in Antigravity Core profiles"
        fi
    fi
}

# ============================================
# 4. Sync Workspace Config
# ============================================
sync_workspace() {
    log "Checking workspace configuration"
    
    # Check if Hermes is pointed to Antigravity Core
    local hermes_cwd=$(grep "cwd:" "$HERMES_CONFIG" 2>/dev/null | head -1 | awk '{print $2}')
    
    if [ "$hermes_cwd" = "/Users/user/antigravity-core-v5-refactor" ]; then
        ok "Hermes workspace already set to Antigravity Core"
    else
        warn "Hermes workspace: $hermes_cwd"
        if [ "$DRY_RUN" = false ]; then
            hermes config set workspace.cwd "$PROJECT" 2>/dev/null
            hermes config set workspace.project_root "$PROJECT" 2>/dev/null
            ok "Workspace updated to: $PROJECT"
        fi
    fi
}

# ============================================
# 5. Show Model Mapping
# ============================================
show_model_mapping() {
    log "Model mapping (Antigravity Core → Hermes)"
    
    echo ""
    echo "  Antigravity Role           →  Hermes Default"
    echo "  ────────────────────────────────────────────"
    echo "  BUILDER_A (qwen3.6-plus)   →  ✓ Primary model"
    echo "  BUILDER_B (qwen3.6-plus)   →  Fallback model"
    echo "  COUNCIL (qwen3.5-plus)     →  Deep reasoning"
    echo "  REVIEWER (qwen3.6-plus)    →  Code review"
    echo "  FALLBACK (gemini-2-flash)  →  Emergency"
    echo ""
}

# ============================================
# MAIN
# ============================================
main() {
    echo ""
    echo -e "\033[0;36m╔══════════════════════════════════════════════════════════╗\033[0m"
    echo -e "\033[0;36m║  ⚕  Hermes ↔ Antigravity Core Configuration Sync        ║\033[0m"
    echo -e "\033[0;36m╚══════════════════════════════════════════════════════════╝\033[0m"
    echo ""
    
    sync_api_keys
    sync_skills
    sync_mcp_configs
    sync_workspace
    show_model_mapping
    
    echo ""
    echo -e "\033[0;32m✅ Sync complete!\033[0m"
    echo ""
    echo "Next steps:"
    echo "  hermes status     — check overall status"
    echo "  hermes doctor     — run diagnostics"
    echo "  hermes chat       — start chatting"
    echo "  hermes tools list — see available tools"
    echo ""
}

main "$@"
