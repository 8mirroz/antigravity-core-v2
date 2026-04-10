#!/bin/bash
# check_reduced_motion.sh — Verify reduced motion compliance
# Usage: scripts/check_reduced_motion.sh [options]
#   --component <name>  Check specific component
#   --all               Check all motion components

set -e

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
REPO_ROOT="$(cd "$SCRIPT_DIR/.." && pwd)"
MOTION_SYSTEM_DIR="$REPO_ROOT/repos/packages/motion-system"

# Colors
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m'

# Counters
TOTAL_COMPONENTS=0
COMPLIANT=0
NON_COMPLIANT=0

show_help() {
  echo "Usage: $0 [options]"
  echo ""
  echo "Options:"
  echo "  --component <name>  Check specific component"
  echo "  --all               Check all motion components"
  echo "  --help              Show this help message"
}

check_component() {
  local component_name="$1"
  local component_file=$(find "$MOTION_SYSTEM_DIR" -name "${component_name}.tsx" 2>/dev/null | head -n 1)
  
  if [ -z "$component_file" ]; then
    echo -e "${YELLOW}⚠️  Component not found: $component_name${NC}"
    return
  fi
  
  TOTAL_COMPONENTS=$((TOTAL_COMPONENTS + 1))
  
  echo -e "Checking: $component_name"
  
  local has_reduced_motion_check=false
  local has_use_reduced_motion_hook=false
  local has_fallback_state=false
  
  # Check for reduced motion hook
  if grep -q "useReducedMotionGate" "$component_file"; then
    has_use_reduced_motion_hook=true
    echo -e "  ${GREEN}✅ Uses useReducedMotionGate hook${NC}"
  else
    echo -e "  ${RED}❌ Missing useReducedMotionGate hook${NC}"
  fi
  
  # Check for reduced motion conditional
  if grep -q "if (reduced)\|reduced ?" "$component_file"; then
    has_reduced_motion_check=true
    echo -e "  ${GREEN}✅ Checks reduced motion state${NC}"
  else
    echo -e "  ${RED}❌ Missing reduced motion conditional${NC}"
  fi
  
  # Check for fallback state (gsap.set)
  if grep -q "gsap.set" "$component_file"; then
    has_fallback_state=true
    echo -e "  ${GREEN}✅ Has fallback state (gsap.set)${NC}"
  else
    echo -e "  ${YELLOW}⚠️  No explicit fallback state found${NC}"
  fi
  
  echo ""
  
  if $has_use_reduced_motion_hook && $has_reduced_motion_check; then
    COMPLIANT=$((COMPLIANT + 1))
    echo -e "  ${GREEN}✅ REDUCED MOTION: COMPLIANT${NC}"
  else
    NON_COMPLIANT=$((NON_COMPLIANT + 1))
    echo -e "  ${RED}❌ REDUCED MOTION: NON-COMPLIANT${NC}"
  fi
  
  echo ""
  echo "  ---"
  echo ""
}

check_all() {
  echo -e "${GREEN}=== Reduced Motion Compliance Check ===${NC}"
  echo ""
  
  # Find all component files
  for component_file in "$MOTION_SYSTEM_DIR"/src/components/*.tsx; do
    if [ -f "$component_file" ]; then
      component_name=$(basename "$component_file" .tsx)
      check_component "$component_name"
    fi
  done
  
  echo "==================================="
  echo ""
  echo -e "Total components: $TOTAL_COMPONENTS"
  echo -e "${GREEN}Compliant: $COMPLIANT${NC}"
  echo -e "${RED}Non-compliant: $NON_COMPLIANT${NC}"
  echo ""
  
  if [ "$NON_COMPLIANT" -gt 0 ]; then
    echo -e "${RED}❌ Reduced motion compliance: FAIL${NC}"
    exit 1
  else
    echo -e "${GREEN}✅ Reduced motion compliance: PASS${NC}"
    exit 0
  fi
}

# Main script
if [ $# -eq 0 ]; then
  show_help
  exit 0
fi

while [[ $# -gt 0 ]]; do
  case $1 in
    --component)
      check_component "$2"
      shift 2
      ;;
    --all)
      check_all
      shift
      ;;
    --help)
      show_help
      exit 0
      ;;
    *)
      echo "Unknown option: $1"
      show_help
      exit 1
      ;;
  esac
done
