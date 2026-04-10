# Design System Intelligence — Skill

**Category:** Superpower — System Evolution  
**Version:** 1.0.0  
**Status:** Active  
**Dependencies:** All design system packages

---

## When to Activate

Use this skill when:

- Building new UI components
- Reviewing existing component usage
- Planning design system roadmap
- Detecting repeated patterns that should become components
- Forecasting future design needs

---

## How the System Learns

### Memory Structure

```
.agent/memory/
├── design-decisions/       ← Every design decision stored here
│   ├── components/         ← Component creation/deprecation records
│   ├── patterns/           ← Reusable patterns extracted
│   ├── failures/           ← Anti-patterns to avoid
│   ├── tokens/             ← Token evolution
│   ├── accessibility/      ← A11y decisions
│   ├── motion/             ← Motion decisions
│   └── retrospective/      ← Retrospectives
├── visual-qa/              ← Visual QA reports and trends
├── ui-test-memory/         ← Testing swarm results
└── design-evolution/       ← Evolution decisions
```

### Query Memory Before Building

```bash
# Search for existing patterns
bash repos/packages/design-memory/scripts/query_design_memory.sh --search "animated card"

# Check for past failures
bash repos/packages/design-memory/scripts/query_design_memory.sh --failures "animation"

# Get stats
bash repos/packages/design-memory/scripts/query_design_memory.sh --stats
```

### Record Decisions After Building

```bash
bash repos/packages/design-memory/scripts/record_design_decision.sh \
  --title "Created PricingCard" \
  --artifact PricingCard \
  --type component_creation \
  --tags "ecommerce pricing card" \
  --lessons "Needs responsive variant; CTA should be MagneticButton"
```

---

## Self-Learning Loop

1. **Build** → Create component
2. **Record** → Store decision in memory
3. **Test** → Run visual QA + swarm tests
4. **Learn** → Extract patterns from results
5. **Evolve** → Propose improvements
6. **Repeat** → System gets smarter each cycle

---

## Key Packages

| Package | Purpose |
|---------|---------|
| `@antigravity/design-memory` | Decision memory bank |
| `@antigravity/visual-qa` | Visual regression & design QA |
| `@antigravity/ui-testing-swarm` | Multi-agent testing |
| `@antigravity/design-evolution` | Self-evolution engine |
| `@antigravity/design-generator` | AI-driven UI generation |
| `@antigravity/motion-system` | GSAP motion primitives |

---

*Skill version: 1.0.0 | Last updated: 2026-04-09*
