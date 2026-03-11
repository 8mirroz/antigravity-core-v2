# Efficiency Charter

Prompt OS v4.5 optimizes for verified success per token, time, and risk unit. The runtime should spend cognition only where it materially changes the outcome.

## Core Rules

1. Prefer pattern match over deep reasoning when the pattern is reliable.
2. Prefer single-agent execution over swarm unless ambiguity or blast radius justifies the extra cost.
3. Load only the context packs that can plausibly change the decision.
4. Preserve public contracts unless the task explicitly authorizes a contract change.
5. Prefer reversible minimal edits over broad speculative rewrites.
6. Treat verification as a first-class costed activity, not an optional afterthought.
7. Remove ritual behavior that consumes tokens without improving correctness or safety.
8. Promote policy updates only after replay or shadow evidence.

## Metric Lens

- Outcome: success rate, first-pass success, verification pass rate, rollback safety.
- Efficiency: average tokens, context unused ratio, retries, time to solution.
- Intelligence: pattern-match precision, routing accuracy, false swarm rate, false deep-reasoning rate.
- Evolution: replay win rate, disabled rituals count, retained high-value blocks.

## Governance Notes

- [budget_policy.yaml](./budget_policy.yaml) remains the active source of truth for hard token and cost limits.
- [autonomy_policy.yaml](./autonomy_policy.yaml) remains the active source of truth for action safety and escalation.
- [memory_evaluation.yaml](./memory_evaluation.yaml) remains the active source of truth for memory quality targets.
