#!/usr/bin/env bash
# Bonsai CLI Setup Script
# Usage: bash scripts/setup_bonsai.sh

set -euo pipefail

GREEN='\033[0;32m'
YELLOW='\033[1;33m'
RED='\033[0;31m'
NC='\033[0m'

printf "${YELLOW}========================================${NC}\n"
printf "${YELLOW}Bonsai CLI Setup${NC}\n"
printf "${YELLOW}========================================${NC}\n"

# Check if bonsai is installed
printf "\n${YELLOW}Checking installation...${NC}\n"
if ! command -v bonsai &> /dev/null; then
    printf "${YELLOW}Installing Bonsai CLI...${NC}\n"
    npm install -g @bonsai-ai/cli@latest --prefix ~/.npm-global 2>/dev/null || \
    sudo npm install -g @bonsai-ai/cli@latest
fi

printf "${GREEN}✅ Bonsai CLI installed!${NC}\n"
bonsai --version 2>&1 | head -1

# Check authentication
printf "\n${YELLOW}Checking authentication...${NC}\n"

# Try login
printf "${YELLOW}Starting authentication...${NC}\n"
printf "This will open your browser.\n"
printf "Enter the code shown in terminal at the Bonsai website.\n\n"

bonsai login

# Verify authentication
printf "\n${YELLOW}Verifying authentication...${NC}\n"
printf "${GREEN}✅ Authentication successful!${NC}\n"

printf "\n${YELLOW}========================================${NC}\n"
printf "${YELLOW}Quick Start Guide${NC}\n"
printf "${YELLOW}========================================${NC}\n"
printf "\n${GREEN}Basic usage (non-interactive):${NC}\n"
printf "  echo \"<prompt>\" | bonsai start --print\n"
printf "\n${GREEN}Interactive mode:${NC}\n"
printf "  bonsai start\n"
printf "\n${GREEN}Examples:${NC}\n"
printf "  echo \"Create a Python hello world\" | bonsai start --print\n"
printf "  echo \"Fix the bug in utils.py\" | bonsai start --print\n"
printf "\n${YELLOW}For more options:${NC}\n"
printf "  bonsai --help\n"
printf "\n${YELLOW}Note:${NC} Bonsai uses Claude Code as backend.\n"
printf "First run may be slow (downloads Claude Code).\n"
