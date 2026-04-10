#!/usr/bin/env bash
# CLI Tools Check and Setup Script
# Usage: bash scripts/cli_tools_check.sh

set -euo pipefail

GREEN='\033[0;32m'
RED='\033[0;31m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

PASS=0
FAIL=0
WARN=0

check_cli() {
    local name="$1"
    local path="$2"
    local version_cmd="$3"
    
    printf "\n=== Checking %s ===\n" "$name"
    
    if command -v "$path" &> /dev/null || [ -f "$path" ]; then
        version=$($version_cmd 2>&1 | head -1)
        printf "${GREEN}✅ %s installed${NC}\n" "$name"
        printf "   Version: %s\n" "$version"
        ((PASS+=1))
    else
        printf "${RED}❌ %s not found${NC}\n" "$name"
        ((FAIL+=1))
    fi
}

check_qwen_cli() {
    printf "\n=== Checking Qwen ===\n"
    if command -v qwen &> /dev/null; then
        local qwen_path
        qwen_path="$(command -v qwen)"
        local version
        version="$(qwen --version 2>&1 | head -1)"
        printf "${GREEN}✅ Qwen installed${NC}\n"
        printf "   Path: %s\n" "$qwen_path"
        printf "   Version: %s\n" "$version"
        ((PASS+=1))
    else
        printf "${RED}❌ Qwen not found${NC}\n"
        ((FAIL+=1))
    fi
}

check_auth() {
    local name="$1"
    local auth_cmd="$2"
    
    printf "\n=== Checking %s Authentication ===\n" "$name"
    
    if eval "$auth_cmd" &> /dev/null; then
        printf "${GREEN}✅ %s authenticated${NC}\n" "$name"
    else
        printf "${YELLOW}⚠️  %s requires authentication${NC}\n" "$name"
        ((WARN+=1))
    fi
}

check_config() {
    local name="$1"
    local config_file="$2"
    
    printf "\n=== Checking %s Configuration ===\n" "$name"
    
    if [ -f "$config_file" ]; then
        printf "${GREEN}✅ %s configured${NC}\n" "$name"
    else
        printf "${YELLOW}⚠️  %s requires configuration${NC}\n" "$name"
        ((WARN+=1))
    fi
}

print_setup_instructions() {
    printf "\n\n${YELLOW}========================================${NC}\n"
    printf "${YELLOW}Setup Instructions${NC}\n"
    printf "${YELLOW}========================================${NC}\n"
    
    if [ $FAIL -gt 0 ] || [ $WARN -gt 0 ]; then
        printf "\n${YELLOW}Qwen CLI${NC}\n"
        printf "   Install/update: npm i -g @qwen-code/qwen-code@latest\n"
        printf "   Verify path: command -v qwen\n"
        
        printf "\n${YELLOW}Kilo CLI (Requires configuration)${NC}\n"
        printf "   Run: kilo\n"
        printf "   Select provider interactively\n"
        
        printf "\n${YELLOW}Cline CLI (Requires authentication)${NC}\n"
        printf "   Run: cline login\n"
        printf "   Or set API key in ~/.cline/config.json\n"
        
        printf "\n${YELLOW}Kiro CLI (Requires authentication)${NC}\n"
        printf "   Run: /Users/user/.local/bin/kiro-cli login\n"
        printf "   Verify: /Users/user/.local/bin/kiro-cli whoami\n"

        printf "\n${YELLOW}Claude Code (Optional authentication)${NC}\n"
        printf "   Local templates/hook workflow works without login.\n"
        printf "   For live Claude model calls: claude auth login\n"

        printf "\n${YELLOW}SuperClaude${NC}\n"
        printf "   Install isolated CLI: python3 -m pipx install SuperClaude\n"
        printf "   Install framework without MCP servers: printf '10\\\\n1,2,3,4\\\\n' | superclaude install --yes --no-update-check\n"
    else
        printf "\n${GREEN}All CLI tools are ready!${NC}\n"
    fi
}

print_summary() {
    printf "\n\n${YELLOW}========================================${NC}\n"
    printf "${YELLOW}Summary${NC}\n"
    printf "${YELLOW}========================================${NC}\n"
    printf "Passed:   ${GREEN}%d${NC}\n" "$PASS"
    printf "Failed:   ${RED}%d${NC}\n" "$FAIL"
    printf "Warnings: ${YELLOW}%d${NC}\n" "$WARN"
    printf "${YELLOW}========================================${NC}\n"
}

# Main execution
printf "${YELLOW}========================================${NC}\n"
printf "${YELLOW}CLI Tools Audit${NC}\n"
printf "${YELLOW}========================================${NC}\n"

# Check installed CLIs
check_cli "Opencode" "/Users/user/.opencode/bin/opencode" "/Users/user/.opencode/bin/opencode --version"
check_qwen_cli
check_cli "Codex" "/usr/local/bin/codex" "/usr/local/bin/codex --version"
check_cli "Claude Code" "/Users/user/.npm-global/bin/claude" "/Users/user/.npm-global/bin/claude --version"
check_cli "SuperClaude" "/Users/user/.local/bin/superclaude" "/Users/user/.local/bin/superclaude --version"
check_cli "Kilo" "/usr/local/bin/kilo" "/usr/local/bin/kilo --version"
check_cli "Cline" "/Users/user/.npm-global/bin/cline" "/Users/user/.npm-global/bin/cline --version"
check_cli "Kiro" "/Users/user/.local/bin/kiro-cli" "/Users/user/.local/bin/kiro-cli --version"

# Check authentication status
printf "\n\n${YELLOW}========================================${NC}\n"
printf "${YELLOW}Authentication Status${NC}\n"
printf "${YELLOW}========================================${NC}\n"

# Codex auth check (requires git repo)
printf "\n=== Codex Authentication ===\n"
if [ -f ~/.codex/config.toml ] || [ -f ~/.config/codex/config.toml ]; then
    printf "${GREEN}✅ Codex config exists${NC}\n"
else
    printf "${YELLOW}⚠️  Codex requires: codex login${NC}\n"
    ((WARN+=1))
fi

# Claude auth check (optional for local template workflow)
printf "\n=== Claude Code Authentication ===\n"
if /Users/user/.npm-global/bin/claude auth status 2>/dev/null | grep -q '"loggedIn": true'; then
    printf "${GREEN}✅ Claude Code authenticated${NC}\n"
else
    printf "${GREEN}✅ Claude Code local-template mode (no auth)${NC}\n"
fi

# Cline auth check
printf "\n=== Cline Authentication ===\n"
if [ -f ~/.cline/config.json ]; then
    if grep -q "apiKey" ~/.cline/config.json 2>/dev/null; then
        printf "${GREEN}✅ Cline API key configured${NC}\n"
    else
        printf "${YELLOW}⚠️  Cline requires: cline login${NC}\n"
        ((WARN+=1))
    fi
else
    printf "${YELLOW}⚠️  Cline requires: cline login${NC}\n"
    ((WARN+=1))
fi

# Kilo config check
printf "\n=== Kilo Configuration ===\n"
if [ -f ~/.kilo/config.json ]; then
    printf "${GREEN}✅ Kilo configured${NC}\n"
else
    printf "${YELLOW}⚠️  Kilo requires: kilo (interactive setup)${NC}\n"
    ((WARN+=1))
fi

# Kiro auth check
printf "\n=== Kiro Authentication ===\n"
if /Users/user/.local/bin/kiro-cli whoami > /dev/null 2>&1; then
    printf "${GREEN}✅ Kiro authenticated${NC}\n"
else
    printf "${YELLOW}⚠️  Kiro requires: kiro-cli login${NC}\n"
    ((WARN+=1))
fi

# Qwen auth check
printf "\n=== Qwen Authentication ===\n"
if command -v qwen > /dev/null 2>&1 && qwen auth status > /dev/null 2>&1; then
    printf "${GREEN}✅ Qwen authenticated${NC}\n"
else
    printf "${YELLOW}⚠️  Qwen may require: qwen auth qwen-oauth${NC}\n"
    ((WARN+=1))
fi

print_setup_instructions
print_summary

# Exit with appropriate code
if [ $FAIL -gt 0 ]; then
    exit 1
else
    exit 0
fi
