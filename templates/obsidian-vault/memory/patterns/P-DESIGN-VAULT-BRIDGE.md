---
created: 2026-04-08
type: pattern
name: P-DESIGN-VAULT-BRIDGE
domain: architecture
hit_rate: 0.0
confidence: 0.85
source: session
task_types: [T4, T5, T6]
complexity_min: C3
tags: [pattern, architecture, design-system, obsidian]
validated: false
---

# Pattern: P-DESIGN-VAULT-BRIDGE — Design System ↔ Obsidian Knowledge Loop

> [!abstract] Summary
> **Domain:** Architecture
> **Min Complexity:** C3
> **Applicable Tasks:** T4 (Architect), T5 (Research), T6 (Design)
> **Validated:** ❌ Pending

## Trigger

**Signal:** Team needs to maintain design system knowledge across code and documentation
**Confidence Threshold:** 0.8

## Action

Create a closed loop between:

```
Design System (code) → Vault (knowledge) → Agent (retrieval) → Design System (improved)
```

### Step 1: Generate Design System
```bash
python3 templates/design/scripts/token_generator.py generate \
  --style glassmorphism \
  --format css \
  --output vault/knowledge/design/tokens/glassmorphism.md
```

### Step 2: Save MASTER.md to Vault
```bash
cp knowledge/design/MASTER.md vault/knowledge/design/MASTER.md
```

### Step 3: Agent Semantic Search
Agent queries vault via obsidian-semantic MCP:
```
Query: "premium card component with glass effect"
→ Returns: P-GLASS-CARD pattern, MASTER.md tokens, session retro
```

### Step 4: Agent Applies Patterns
Agent uses retrieved patterns to implement task:
```tsx
<Card variant="glass" padding="md" hover="lift">
```

### Step 5: Write-Back Results
After C3+ task, agent writes retro:
```bash
obsidian-memory MCP → vault/memory/sessions/YYYY-MM-DD-task.md
```

### Step 6: Update Patterns
If new variant discovered, update pattern:
```bash
vault/memory/patterns/P-GLASS-CARD.md → add liquid variant
```

## Expected Outcome

Design system evolves through usage:
- New variants added to component library
- Token values refined based on feedback
- Patterns validated or deprecated
- Knowledge graph becomes denser over time

## Evidence

### Where It Worked
- [[2026-04-08-design-system-v3]] — Initial loop established

### Where It Failed
- None yet (pattern is new)

### Metrics
| Session | Success? | Tokens Saved | Time Saved |
|---------|----------|--------------|------------|
| design-system-v3 | ✅ | ~500 | 15 min |

## Variations

| Variant | Context | Difference |
|---------|---------|------------|
| Manual loop | Small team | Generate + sync manually |
| Auto loop | CI/CD pipeline | Auto-generate + sync on commit |
| Agent loop | Full MCP setup | Agent handles all steps |

## Related Patterns

- [[P-CVA-COMPONENT]] — Component architecture
- [[P-GLASS-CARD]] — Glass card pattern
- [[P-AURORA-GRADIENT]] — Aurora gradient

## Validation Checklist

- [ ] Applied in 3+ sessions successfully
- [ ] Hit rate > 0.8
- [ ] No regressions caused
- [ ] Documented with examples
- [ ] Linked to relevant ADRs

## Evolution Log

| Date | Change | By |
|------|--------|----|
| 2026-04-08 | Initial pattern from v3.0 session | agent |
