---
created: 2026-04-09
type: decision
loops: karpathy, rsi, darwin-goedel, pantheon, self-improving, swarm, ralph, agentic-ci, self-driving, meta-learning
---

# Evolution Cycle Decisions (2026-04-09)

## Decision 1: In-process evolution
- **Problem**: Sub-agent spawn has 300s timeout, complex cycles fail
- **Solution**: Execute evolution inline in main session
- **Evidence**: RSI found timeout failures; in-process has no ceiling
- **Governance**: tool_usage_refinement (weight 9, auto_promote)
- **Rollback**: Revert to zera-evolve.sh

## Decision 2: Governance schema weights
- **Problem**: 15 candidate classes had no weights, UCB scoring ineffective
- **Solution**: Added weight (1-9) and description to all 15 classes
- **Evidence**: governance schema review
- **Governance**: governance_affecting (weight 5, review_required)
- **Rollback**: Revert governance.json

## Decision 3: Fallback chain v3
- **Problem**: Fallback only had 2 levels (gpt-4o-mini + ollama)
- **Solution**: 10-level chain: minimax → claude-sonnet → gemini → qwen → deepseek → openrouter → ollama
- **Evidence**: opencode-zen API discovery via swarm (claude-sonnet-4-6, gemini-3.1-pro available)
- **Governance**: tool_usage_refinement (weight 9)
- **Rollback**: Restore fallback_providers in zera/config.yaml
