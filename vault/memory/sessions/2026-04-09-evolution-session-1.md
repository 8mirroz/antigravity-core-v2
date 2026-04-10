---
created: 2026-04-09
type: session_summary
duration: long_session
---

# Evolution Session Summary

## What happened
- Artem asked to run infinite self-evolution loops
- Executed 10 loops in sequence: karpathy → rsi → darwin-goedel → pantheon → self-improving → swarm → rsi → darwin-goedel → karpathy → ...

## Key patterns observed
- In-process evolution much faster (no IPC/sub-agent overhead)
- Governance schema was empty — filled all 15 weights
- opencode-zen has claude-sonnet-4-6 and gemini-3.1-pro — better than qwen/deepseek
- Evolution.jsonl needs maintenance: mixed statuses, need cleanup

## Lessons learned
- Always use vault-first reasoning before answering project questions
- Governance schema is source of truth for candidate classification
- Empty signals are expected when first bootstrapping — fill naturally
- Token efficiency drops during long multi-cycle sessions

## Follow-up actions
- [ ] Get EXA_API_KEY for scout_daemon (currently skipped)
- [ ] Consider splitting antigravity skill into domain-specific skills
- [ ] Verify UCB scoring works with new governance weights
