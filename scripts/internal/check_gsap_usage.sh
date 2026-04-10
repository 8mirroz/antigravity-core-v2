#!/bin/bash
# check_gsap_usage.sh — Scan codebase for GSAP usage patterns and anti-patterns
# Usage: scripts/check_gsap_usage.sh [options]
#   --count          Show instance counts
#   --detailed       Show detailed report per file
#   --validate <ComponentName>  Validate specific component
#   --anti-patterns  Check for common anti-patterns
#   --memory-test <ComponentName>  Test for memory leaks

set -e

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
REPO_ROOT="$(cd "$SCRIPT_DIR/.." && pwd)"
MOTION_SYSTEM_DIR="$REPO_ROOT/repos/packages/motion-system"
REPOS_DIR="$REPO_ROOT/repos"

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

# Counters
TOTAL_IMPORTS=0
TOTAL_SCROLLTRIGGERS=0
TOTAL_CONTEXT_USAGE=0
TOTAL_CLEANUP_USAGE=0
ANTI_PATTERNS_FOUND=0

show_help() {
  echo "Usage: $0 [options]"
  echo ""
  echo "Options:"
  echo "  --count          Show instance counts"
  echo "  --detailed       Show detailed report per file"
  echo "  --validate <ComponentName>  Validate specific component"
  echo "  --anti-patterns  Check for common anti-patterns"
  echo "  --memory-test <ComponentName>  Test for memory leaks"
  echo "  --help           Show this help message"
}

count_instances() {
  echo -e "${GREEN}=== GSAP Usage Counts ===${NC}"
  echo ""
  
  # Count GSAP imports
  TOTAL_IMPORTS=$(grep -r "from 'gsap'" --include="*.ts" --include="*.tsx" "$REPOS_DIR" 2>/dev/null | wc -l | tr -d ' ')
  echo "Total GSAP imports: $TOTAL_IMPORTS"
  
  # Count ScrollTrigger usage
  TOTAL_SCROLLTRIGGERS=$(grep -r "ScrollTrigger" --include="*.ts" --include="*.tsx" "$REPOS_DIR" 2>/dev/null | wc -l | tr -d ' ')
  echo "Total ScrollTrigger references: $TOTAL_SCROLLTRIGGERS"
  
  # Count gsap.context() usage
  TOTAL_CONTEXT_USAGE=$(grep -r "gsap.context" --include="*.ts" --include="*.tsx" "$REPOS_DIR" 2>/dev/null | wc -l | tr -d ' ')
  echo "Total gsap.context() usage: $TOTAL_CONTEXT_USAGE"
  
  # Count cleanup patterns
  TOTAL_CLEANUP_USAGE=$(grep -r "ctx.revert\|\.revert()" --include="*.ts" --include="*.tsx" "$REPOS_DIR" 2>/dev/null | wc -l | tr -d ' ')
  echo "Total cleanup patterns (ctx.revert): $TOTAL_CLEANUP_USAGE"
  
  echo ""
  
  # Check budget compliance
  if [ "$TOTAL_SCROLLTRIGGERS" -gt 15 ]; then
    echo -e "${RED}⚠️  WARNING: ScrollTrigger count ($TOTAL_SCROLLTRIGGERS) exceeds desktop budget (15)${NC}"
  else
    echo -e "${GREEN}✅ ScrollTrigger count within budget${NC}"
  fi
}

show_detailed_report() {
  echo -e "${GREEN}=== Detailed GSAP Usage Report ===${NC}"
  echo ""
  
  # Find all files with GSAP imports
  echo "Files with GSAP imports:"
  grep -r "from 'gsap'" --include="*.ts" --include="*.tsx" "$REPOS_DIR" 2>/dev/null | while read -r line; do
    file=$(echo "$line" | cut -d: -f1)
    rel_file="${file#$REPO_ROOT/}"
    echo "  - $rel_file"
  done
  
  echo ""
  echo "Files with ScrollTrigger:"
  grep -r "ScrollTrigger" --include="*.ts" --include="*.tsx" "$REPOS_DIR" 2>/dev/null | cut -d: -f1 | sort -u | while read -r file; do
    rel_file="${file#$REPO_ROOT/}"
    echo "  - $rel_file"
  done
}

validate_component() {
  local component_name="$1"
  local component_file=""
  
  echo -e "${GREEN}=== Validating Component: $component_name ===${NC}"
  echo ""
  
  # Find component file
  component_file=$(find "$MOTION_SYSTEM_DIR" -name "${component_name}.tsx" -o -name "${component_name}.ts" 2>/dev/null | head -n 1)
  
  if [ -z "$component_file" ]; then
    echo -e "${RED}❌ Component file not found: $component_name${NC}"
    exit 1
  fi
  
  local has_context=false
  local has_cleanup=false
  local has_reduced_motion=false
  local has_ssr_guard=false
  local has_types=false
  
  # Check for gsap.context()
  if grep -q "gsap.context" "$component_file"; then
    has_context=true
    echo -e "${GREEN}✅ Uses gsap.context()${NC}"
  else
    echo -e "${RED}❌ Missing gsap.context()${NC}"
  fi
  
  # Check for cleanup
  if grep -q "ctx.revert\|\.revert()" "$component_file"; then
    has_cleanup=true
    echo -e "${GREEN}✅ Has cleanup (ctx.revert)${NC}"
  else
    echo -e "${RED}❌ Missing cleanup (ctx.revert)${NC}"
  fi
  
  # Check for reduced motion
  if grep -q "useReducedMotionGate\|prefers-reduced-motion" "$component_file"; then
    has_reduced_motion=true
    echo -e "${GREEN}✅ Checks reduced motion preference${NC}"
  else
    echo -e "${RED}❌ Missing reduced motion check${NC}"
  fi
  
  # Check for SSR guard
  if grep -q "typeof window\|'use client'" "$component_file"; then
    has_ssr-guard=true
    echo -e "${GREEN}✅ Has SSR guard${NC}"
  else
    echo -e "${RED}❌ Missing SSR guard${NC}"
  fi
  
  # Check for TypeScript types
  if grep -q "interface\|type " "$component_file"; then
    has_types=true
    echo -e "${GREEN}✅ Has TypeScript types${NC}"
  else
    echo -e "${YELLOW}⚠️  Missing TypeScript types${NC}"
  fi
  
  echo ""
  
  # Overall result
  if $has_context && $has_cleanup && $has_reduced_motion && $has_ssr_guard; then
    echo -e "${GREEN}✅ Component validation: PASS${NC}"
    return 0
  else
    echo -e "${RED}❌ Component validation: FAIL${NC}"
    return 1
  fi
}

check_anti_patterns() {
  echo -e "${GREEN}=== Anti-Pattern Detection ===${NC}"
  echo ""
  
  # Check for direct GSAP import without wrapper
  echo "Checking for direct GSAP imports outside motion-system..."
  direct_imports=$(grep -r "from 'gsap'" --include="*.ts" --include="*.tsx" "$REPOS_DIR" 2>/dev/null | grep -v "motion-system" | grep -v "gsap-public" || true)
  
  if [ -n "$direct_imports" ]; then
    echo -e "${YELLOW}⚠️  Found direct GSAP imports outside motion-system:${NC}"
    echo "$direct_imports" | while read -r line; do
      file=$(echo "$line" | cut -d: -f1)
      rel_file="${file#$REPO_ROOT/}"
      echo "  - $rel_file"
    done
    ANTI_PATTERNS_FOUND=$((ANTI_PATTERNS_FOUND + 1))
  else
    echo -e "${GREEN}✅ All GSAP imports within motion-system${NC}"
  fi
  
  echo ""
  
  # Check for ScrollTrigger without cleanup
  echo "Checking for ScrollTrigger without cleanup..."
  grep -r "ScrollTrigger.create\|ScrollTrigger({" --include="*.ts" --include="*.tsx" "$REPOS_DIR" 2>/dev/null | while read -r line; do
    file=$(echo "$line" | cut -d: -f1)
    if ! grep -q "ctx.revert\|\.revert()" "$file"; then
      rel_file="${file#$REPO_ROOT/}"
      echo -e "${RED}❌ ScrollTrigger without cleanup: $rel_file${NC}"
      ANTI_PATTERNS_FOUND=$((ANTI_PATTERNS_FOUND + 1))
    fi
  done
  
  echo ""
  
  # Check for hardcoded durations
  echo "Checking for hardcoded durations (magic numbers)..."
  grep -r "duration: [0-9]" --include="*.ts" --include="*.tsx" "$REPOS_DIR" 2>/dev/null | grep -v "motion-system" | grep -v "gsap-public" | grep -v "node_modules" | while read -r line; do
    file=$(echo "$line" | cut -d: -f1)
    rel_file="${file#$REPO_ROOT/}"
    echo -e "${YELLOW}⚠️  Hardcoded duration: $rel_file${NC}"
  done
  
  echo ""
  
  # Check for window access outside useEffect
  echo "Checking for window/document access outside useEffect..."
  grep -rn "window\.\|document\." --include="*.ts" --include="*.tsx" "$REPOS_DIR" 2>/dev/null | grep -v "useEffect\|typeof window\|motion-system" | grep -v "gsap-public" | grep -v "node_modules" | head -n 10 | while read -r line; do
    file=$(echo "$line" | cut -d: -f1)
    rel_file="${file#$REPO_ROOT/}"
    echo -e "${YELLOW}⚠️  Potential SSR issue: $rel_file${NC}"
  done
  
  echo ""
  
  if [ "$ANTI_PATTERNS_FOUND" -eq 0 ]; then
    echo -e "${GREEN}✅ No critical anti-patterns found${NC}"
  else
    echo -e "${RED}❌ Found $ANTI_PATTERNS_FOUND anti-pattern(s)${NC}"
  fi
}

memory_test() {
  local component_name="$1"
  echo -e "${GREEN}=== Memory Leak Test: $component_name ===${NC}"
  echo ""
  
  echo "Note: Full memory test requires runtime environment."
  echo "Running static analysis instead..."
  echo ""
  
  local component_file=$(find "$MOTION_SYSTEM_DIR" -name "${component_name}.tsx" -o -name "${component_name}.ts" 2>/dev/null | head -n 1)
  
  if [ -z "$component_file" ]; then
    echo -e "${RED}❌ Component file not found: $component_name${NC}"
    exit 1
  fi
  
  # Check for cleanup in useEffect return
  if grep -A 10 "useEffect" "$component_file" | grep -q "return.*revert\|return.*kill"; then
    echo -e "${GREEN}✅ Cleanup found in useEffect return${NC}"
  else
    echo -e "${RED}❌ No cleanup found in useEffect return${NC}"
  fi
  
  # Check for ScrollTrigger cleanup
  if grep -q "ScrollTrigger" "$component_file"; then
    if grep -q "ctx.revert\|ScrollTrigger.getAll().forEach.*kill" "$component_file"; then
      echo -e "${GREEN}✅ ScrollTrigger cleanup present${NC}"
    else
      echo -e "${RED}❌ ScrollTrigger cleanup missing${NC}"
    fi
  fi
  
  echo ""
  echo "For runtime memory test, use browser DevTools:"
  echo "1. Open Performance tab"
  echo "2. Record while mounting/unmounting component 10 times"
  echo "3. Check for memory increase >1MB per cycle"
}

# Main script logic
if [ $# -eq 0 ]; then
  show_help
  exit 0
fi

while [[ $# -gt 0 ]]; do
  case $1 in
    --count)
      count_instances
      shift
      ;;
    --detailed)
      show_detailed_report
      shift
      ;;
    --validate)
      validate_component "$2"
      shift 2
      ;;
    --anti-patterns)
      check_anti_patterns
      shift
      ;;
    --memory-test)
      memory_test "$2"
      shift 2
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
