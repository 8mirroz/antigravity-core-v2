#!/usr/bin/env bash
# Cline CLI Setup Script
# Usage: bash scripts/setup_cline.sh

set -euo pipefail

GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m'

printf "${YELLOW}========================================${NC}\n"
printf "${YELLOW}Cline CLI Setup${NC}\n"
printf "${YELLOW}========================================${NC}\n"

# Check if cline is installed
if ! command -v cline &> /dev/null; then
    printf "${YELLOW}Installing Cline CLI...${NC}\n"
    npm install -g cline
fi

printf "${GREEN}Cline CLI installed!${NC}\n"

# Check for existing auth
printf "\n${YELLOW}Checking authentication...${NC}\n"
if [ -f ~/.cline/config.json ]; then
    if grep -q "apiKey" ~/.cline/config.json 2>/dev/null; then
        printf "${GREEN}✅ API key already configured${NC}\n"
    else
        printf "${YELLOW}⚠️  API key not found${NC}\n"
        printf "\n${YELLOW}Starting login process...${NC}\n"
        cline login
    fi
else
    printf "${YELLOW}No config file found.${NC}\n"
    printf "\n${YELLOW}Starting login process...${NC}\n"
    cline login
fi

# Verify authentication
printf "\n${YELLOW}Verifying authentication...${NC}\n"
if [ -f ~/.cline/config.json ] && grep -q "apiKey" ~/.cline/config.json 2>/dev/null; then
    printf "${GREEN}✅ Authentication successful${NC}\n"
else
    printf "${RED}❌ Authentication failed${NC}\n"
    printf "\n${YELLOW}Manual setup:${NC}\n"
    printf "1. Get API key from https://cline.ai\n"
    printf "2. Create ~/.cline/config.json:\n"
    printf '   {"apiKey": "your-api-key-here"}\n'
    exit 1
fi

printf "\n${YELLOW}========================================${NC}\n"
printf "${YELLOW}Quick Start Guide${NC}\n"
printf "${YELLOW}========================================${NC}\n"
printf "\nBasic usage:\n"
printf "  cline \"<prompt>\"\n"
printf "\nYOLO mode (auto-approve):\n"
printf "  cline --yolo \"<prompt>\"\n"
printf "\nPlan mode (review before changes):\n"
printf "  cline --plan \"<prompt>\"\n"
printf "\nAct mode (execute immediately):\n"
printf "  cline --act \"<prompt>\"\n"
printf "\nWith timeout:\n"
printf "  cline --yolo --timeout 120 \"<prompt>\"\n"
printf "\nFor more options:\n"
printf "  cline --help\n"
