#!/bin/bash
# validate_motion_performance.sh — Performance validation for GSAP animations
# Usage: scripts/validate_motion_performance.sh [options]
#   --component <name>  Test specific component
#   --page <path>       Test specific page
#   --budget            Show current budget status

set -e

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
REPO_ROOT="$(cd "$SCRIPT_DIR/.." && pwd)"

# Colors
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m'

show_help() {
  echo "Usage: $0 [options]"
  echo ""
  echo "Options:"
  echo "  --component <name>  Test specific component"
  echo "  --page <path>       Test specific page"
  echo "  --budget            Show current budget status"
  echo "  --help              Show this help message"
}

show_budget() {
  echo -e "${BLUE}=== Motion Performance Budgets ===${NC}"
  echo ""
  
  echo -e "${GREEN}Mobile Budget:${NC}"
  echo "  Max simultaneous animations: 5"
  echo "  Max animation duration: 1200ms"
  echo "  Max ScrollTrigger instances: 8"
  echo "  Max main thread blocking: 50ms"
  echo "  Target FPS: 55"
  echo ""
  
  echo -e "${GREEN}Desktop Budget:${NC}"
  echo "  Max simultaneous animations: 12"
  echo "  Max animation duration: 2000ms"
  echo "  Max ScrollTrigger instances: 15"
  echo "  Max main thread blocking: 100ms"
  echo "  Target FPS: 60"
}

test_component() {
  local component_name="$1"
  
  echo -e "${BLUE}=== Performance Test: $component_name ===${NC}"
  echo ""
  
  echo "Note: Full performance test requires browser automation."
  echo "Running static analysis checks..."
  echo ""
  
  # Find component file
  local component_file=$(find "$REPO_ROOT/repos/packages/motion-system" -name "${component_name}.tsx" 2>/dev/null | head -n 1)
  
  if [ -z "$component_file" ]; then
    echo -e "${RED}❌ Component not found: $component_name${NC}"
    exit 1
  fi
  
  # Check for expensive property animations
  if grep -q "width:\|height:\|top:\|left:" "$component_file"; then
    echo -e "${RED}❌ Animates layout properties (width/height/top/left)${NC}"
    echo "   Use transform: scale() or translateY() instead"
  else
    echo -e "${GREEN}✅ Only safe properties animated (transform/opacity)${NC}"
  fi
  
  # Check duration
  local max_duration=$(grep -o "duration: [0-9.]*" "$component_file" 2>/dev/null | grep -o "[0-9.]*" | sort -n | tail -n 1 || echo "0")
  
  if [ -n "$max_duration" ] && [ "$(echo "$max_duration > 2.0" | bc -l 2>/dev/null || echo 0)" -eq 1 ]; then
    echo -e "${YELLOW}⚠️  Animation duration ($max_duration s) exceeds desktop budget (2.0s)${NC}"
  else
    echo -e "${GREEN}✅ Animation duration within budget${NC}"
  fi
  
  # Check ScrollTrigger count
  local scrolltrigger_count=$(grep -c "ScrollTrigger" "$component_file" 2>/dev/null || echo "0")
  
  if [ "$scrolltrigger_count" -gt 2 ]; then
    echo -e "${YELLOW}⚠️  Multiple ScrollTrigger instances ($scrolltrigger_count) — verify necessity${NC}"
  else
    echo -e "${GREEN}✅ ScrollTrigger count reasonable ($scrolltrigger_count)${NC}"
  fi
  
  echo ""
  echo "For runtime performance test, use browser DevTools:"
  echo "1. Open Performance tab"
  echo "2. Enable mobile emulation (Moto G4)"
  echo "3. Record animation playback"
  echo "4. Check FPS (target: 55+ mobile, 60 desktop)"
  echo "5. Check main thread blocking (target: <50ms mobile, <100ms desktop)"
}

# Main script
if [ $# -eq 0 ]; then
  show_help
  exit 0
fi

while [[ $# -gt 0 ]]; do
  case $1 in
    --component)
      test_component "$2"
      shift 2
      ;;
    --page)
      echo "Page testing requires browser automation — not yet implemented"
      echo "Use Lighthouse CI or WebPageTest for page-level performance"
      shift 2
      ;;
    --budget)
      show_budget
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
