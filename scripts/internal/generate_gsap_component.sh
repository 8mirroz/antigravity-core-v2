#!/bin/bash
# generate_gsap_component.sh — Scaffold a new GSAP component with all required files
# Usage: scripts/generate_gsap_component.sh --name ComponentName --pattern <pattern-type>
#
# Pattern types:
#   reveal        — Entrance animation (like AnimatedReveal)
#   stagger       — Staggered list (like StaggerList)
#   interaction   — User interaction (like MagneticButton)
#   text          — Text animation (like TextSplitReveal)
#   timeline      — Timeline choreography (like HeroTimeline)
#   scroll        — Scroll-driven (like ParallaxSection)
#   pinned        — Pinned story section (like PinnedStorySection)

set -e

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
REPO_ROOT="$(cd "$SCRIPT_DIR/.." && pwd)"
MOTION_SYSTEM_DIR="$REPO_ROOT/repos/packages/motion-system"

# Colors
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m'

show_help() {
  echo -e "${BLUE}=== GSAP Component Generator ===${NC}"
  echo ""
  echo "Usage: $0 --name ComponentName --pattern <pattern-type>"
  echo ""
  echo "Pattern types:"
  echo "  reveal        — Entrance animation (like AnimatedReveal)"
  echo "  stagger       — Staggered list (like StaggerList)"
  echo "  interaction   — User interaction (like MagneticButton)"
  echo "  text          — Text animation (like TextSplitReveal)"
  echo "  timeline      — Timeline choreography (like HeroTimeline)"
  echo "  scroll        — Scroll-driven (like ParallaxSection)"
  echo "  pinned        — Pinned story section (like PinnedStorySection)"
  echo ""
  echo "Example:"
  echo "  $0 --name MyComponent --pattern reveal"
}

# Parse arguments
COMPONENT_NAME=""
PATTERN_TYPE=""

while [[ $# -gt 0 ]]; do
  case $1 in
    --name)
      COMPONENT_NAME="$2"
      shift 2
      ;;
    --pattern)
      PATTERN_TYPE="$2"
      shift 2
      ;;
    --help)
      show_help
      exit 0
      ;;
    *)
      echo -e "${RED}Unknown option: $1${NC}"
      show_help
      exit 1
      ;;
  esac
done

# Validate arguments
if [ -z "$COMPONENT_NAME" ]; then
  echo -e "${RED}❌ Component name is required${NC}"
  show_help
  exit 1
fi

if [ -z "$PATTERN_TYPE" ]; then
  echo -e "${RED}❌ Pattern type is required${NC}"
  show_help
  exit 1
fi

# Validate pattern type
VALID_PATTERNS=("reveal" "stagger" "interaction" "text" "timeline" "scroll" "pinned")
if [[ ! " ${VALID_PATTERNS[@]} " =~ " ${PATTERN_TYPE} " ]]; then
  echo -e "${RED}❌ Invalid pattern type: $PATTERN_TYPE${NC}"
  echo -e "Valid types: ${VALID_PATTERNS[*]}"
  exit 1
fi

# Check if component already exists
COMPONENT_FILE="$MOTION_SYSTEM_DIR/src/components/${COMPONENT_NAME}.tsx"
if [ -f "$COMPONENT_FILE" ]; then
  echo -e "${RED}❌ Component already exists: $COMPONENT_NAME${NC}"
  exit 1
fi

echo -e "${BLUE}=== Generating Component: $COMPONENT_NAME ===${NC}"
echo ""

# Create component file
cat > "$COMPONENT_FILE" << EOF
'use client';

import { useEffect, useRef, forwardRef } from 'react';
import { gsap } from 'gsap';
import { useReducedMotionGate } from '../hooks/useReducedMotionGate';
import { MotionConfig } from '../types';

export interface ${COMPONENT_NAME}Props {
  children: React.ReactNode;
  className?: string;
  config?: MotionConfig;
  as?: keyof JSX.IntrinsicElements;
}

/**
 * ${COMPONENT_NAME} — [Component description]
 * 
 * [Detailed description of what this component does]
 * Respects reduced motion preferences and provides SSR-safe fallback.
 * 
 * @example
 * \`\`\`tsx
 * <${COMPONENT_NAME} config={{ duration: 0.6 }}>
 *   Content to animate
 * </${COMPONENT_NAME}>
 * \`\`\`
 * 
 * Performance:
 * - FPS: 60 (desktop), 55+ (mobile)
 * - Duration: [duration]s default
 * - Triggers: [count] ScrollTrigger max
 * 
 * Accessibility:
 * - Respects prefers-reduced-motion
 * - Keyboard navigable
 * - Screen reader compatible
 */
export const ${COMPONENT_NAME} = forwardRef<HTMLElement, ${COMPONENT_NAME}Props>(
  function ${COMPONENT_NAME}(
    { children, className, config, as: Component = 'div' },
    externalRef
  ) {
    const internalRef = useRef<HTMLElement>(null);
    const { reduced } = useReducedMotionGate();

    const {
      duration = 0.6,
      ease = 'power3.out',
      delay = 0,
    } = config || {};

    useEffect(() => {
      const element = internalRef.current;
      if (!element) return;

      // Handle reduced motion — show final state immediately
      if (reduced) {
        gsap.set(element, {
          opacity: 1,
          y: 0,
          immediateRender: true,
        });
        return;
      }

      // Full animation with gsap.context for cleanup
      const ctx = gsap.context(() => {
        // TODO: Add animation logic based on pattern type: $PATTERN_TYPE
        gsap.from(element, {
          opacity: 0,
          y: 30,
          duration,
          delay,
          ease,
        });
      });

      return () => ctx.revert();
    }, [reduced, duration, delay, ease]);

    return (
      <Component
        ref={(node) => {
          internalRef.current = node;
          if (typeof externalRef === 'function') {
            externalRef(node);
          } else if (externalRef) {
            externalRef.current = node;
          }
        }}
        className={className}
      >
        {children}
      </Component>
    );
  }
);
EOF

echo -e "${GREEN}✅ Created: src/components/${COMPONENT_NAME}.tsx${NC}"

# Create test file
TEST_FILE="$MOTION_SYSTEM_DIR/tests/${COMPONENT_NAME}.test.tsx"
cat > "$TEST_FILE" << EOF
import { describe, it, expect } from 'vitest';
import { render } from '@testing-library/react';
import { ${COMPONENT_NAME} } from '../src/components/${COMPONENT_NAME}';

describe('${COMPONENT_NAME}', () => {
  it('should render without crashing', () => {
    const { container } = render(<${COMPONENT_NAME}>Test content</${COMPONENT_NAME}>);
    expect(container).toBeTruthy();
  });

  it('should respect reduced motion preference', () => {
    // TODO: Add test for reduced motion behavior
    expect(true).toBe(true);
  });

  it('should cleanup on unmount', () => {
    // TODO: Add test for cleanup
    expect(true).toBe(true);
  });
});
EOF

echo -e "${GREEN}✅ Created: tests/${COMPONENT_NAME}.test.tsx${NC}"

# Update index.ts to export new component
INDEX_FILE="$MOTION_SYSTEM_DIR/src/index.ts"
if ! grep -q "export { ${COMPONENT_NAME} }" "$INDEX_FILE"; then
  # Add export before the last line (types export)
  sed -i.bak "/^export type {/i\\
export { ${COMPONENT_NAME} } from './components/${COMPONENT_NAME}';
" "$INDEX_FILE"
  rm -f "${INDEX_FILE}.bak"
  echo -e "${GREEN}✅ Updated: src/index.ts (added export)${NC}"
fi

echo ""
echo -e "${BLUE}=== Next Steps ===${NC}"
echo ""
echo "1. Edit component: $COMPONENT_FILE"
echo "2. Implement animation logic for pattern: $PATTERN_TYPE"
echo "3. Add tests: $TEST_FILE"
echo "4. Update UI_TOKENS_CACHE.json if this is a new public pattern"
echo "5. Run validation: scripts/check_gsap_usage.sh --validate $COMPONENT_NAME"
echo ""
echo -e "${GREEN}✅ Component generation complete!${NC}"
