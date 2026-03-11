#!/usr/bin/env bash
# Kilo CLI Setup Script
# Usage: bash scripts/setup_kilo.sh

set -euo pipefail

GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m'

printf "${YELLOW}========================================${NC}\n"
printf "${YELLOW}Kilo CLI Setup${NC}\n"
printf "${YELLOW}========================================${NC}\n"

# Check if kilo is installed
if ! command -v kilo &> /dev/null; then
    printf "${YELLOW}Installing Kilo CLI...${NC}\n"
    npm install -g kilocode
fi

printf "\n${GREEN}Kilo CLI installed!${NC}\n"

# Check for existing config
if [ -f ~/.kilo/config.json ]; then
    printf "${GREEN}Configuration already exists.${NC}\n"
    printf "Current config:\n"
    cat ~/.kilo/config.json
    printf "\n\n${YELLOW}To reconfigure, delete config and run setup again:${NC}\n"
    printf "   rm ~/.kilo/config.json\n"
    printf "   bash scripts/setup_kilo.sh\n"
else
    printf "\n${YELLOW}Starting interactive setup...${NC}\n"
    printf "Select your preferred AI provider when prompted.\n\n"
    
    # Run kilo interactive
    kilo
    
    printf "\n${GREEN}Kilo CLI configured successfully!${NC}\n"
fi

# Verify configuration
printf "\n${YELLOW}Verifying configuration...${NC}\n"
if [ -f ~/.kilo/config.json ]; then
    printf "${GREEN}✅ Configuration file created${NC}\n"
    printf "Config location: ~/.kilo/config.json\n"
else
    printf "${RED}❌ Configuration failed${NC}\n"
    exit 1
fi

printf "\n${YELLOW}========================================${NC}\n"
printf "${YELLOW}Quick Start Guide${NC}\n"
printf "${YELLOW}========================================${NC}\n"
printf "\nBasic usage:\n"
printf "  kilo --auto --yolo \"<prompt>\"\n"
printf "\nMode-based execution:\n"
printf "  kilo --auto --mode architect \"<design task>\"\n"
printf "  kilo --auto --mode code \"<implementation>\"\n"
printf "  kilo --auto --mode review \"<review task>\"\n"
printf "\nParallel branch mode:\n"
printf "  kilo --auto --parallel \"<feature>\"\n"
printf "\nFor more options:\n"
printf "  kilo --help\n"
