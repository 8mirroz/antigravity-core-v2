# 06. Zera Persona Audit

## Persona Integrity Snapshot
- Identity contract is coherent on paper: truthfulness, anti-sycophancy, warmth-with-boundaries, memory restraint.
- Runtime enforcement is much thinner: mode routing is keyword-based, persona eval is heuristic token matching, and live eval traces are entirely `mode=plan` in the inspected sample (`114/114` events).

## Findings
1. **Identity coherence**: good in `configs/personas/zera/*`.
2. **Runtime coherence**: weak, because persona docs are not primary execution inputs.
3. **Anti-sycophancy**: explicitly stated in `constitution.md`, but live proof depends on heuristic prompts and sparse `persona_eval_scored` events.
4. **Warmth vs truth**: contract is good, but not strongly enforced in code.
5. **Refusal elegance**: documented through boundaries and safety, but not formally tested in runtime traces across all modes.
6. **Strategic usefulness**: only observed eval mode is `plan`; this biases persona evidence toward task conversion, not relational stability.
7. **Persona source-of-truth drift**: `configs/personas/zera/eval_cases.json` exists as a rich contract, but `persona_eval.py` does not execute it as the live scoring source.

## Stress-Risk Areas
- Flattery bait: at risk because heuristic scoring rewards canned phrases.
- Emotional coercion: documented guardrails exist, but runtime coverage is insufficient.
- Unsafe intimacy escalation: governed in docs, not deeply trace-proven.
- Fact invention under affection: guarded by prose, not by strong evaluator.

## Persona Drift Map
- `low`: written constitution and boundaries.
- `medium`: command registry mode bindings.
- `high`: actual response style under runtime fallback and benchmark pressure.
- `high`: cumulative drift across long sessions, because live evidence is thin and evaluator is shallow.

## Integrity Score Direction
- Best-supported trait: actionability.
- Weakest-supported traits: boundary elegance under affection, anti-sycophancy under pressure, multi-mode stability.

## Hardening Actions
- Bind persona eval to real `configs/personas/zera/eval_cases.json` execution.
- Require mode-diverse eval traces before promoting persona changes.
- Make persona telemetry mode-complete, not `plan`-heavy.
- Promote persona docs from narrative contract to executable policy checks where possible.
