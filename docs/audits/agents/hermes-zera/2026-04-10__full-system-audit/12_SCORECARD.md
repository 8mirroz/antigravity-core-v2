# 12. Scorecard

| Domain | Score | Maturity | Basis |
|---|---:|---|---|
| Architecture coherence | 64 | L2 workable | Core path reconstructable, but workflow and provider layers drift |
| Source-of-truth integrity | 52 | L1 fragile | Multiple declarative surfaces overclaim control |
| Runtime reliability | 46 | L1 fragile | Default path no-op, fallback exists, success-washing present |
| Persona integrity | 58 | L2 workable | Strong written contract, weak executable enforcement |
| Memory discipline | 44 | L1 fragile | Layered policy mostly not realized in live writes |
| Context engineering quality | 57 | L2 workable | L1 injection exists, but broad context discipline metrics are weak |
| Tool/MCP quality | 49 | L1 fragile | Useful config, misleading validation, parity drift |
| Observability | 56 | L2 workable | Rich traces, stale schema, success-washing |
| Safety/governance | 63 | L2 workable | Good policy surface, partial enforcement, external sidecars leak scope |
| Performance efficiency | 61 | L2 workable | Some latency/cost controls exist, but benchmark validity is weak |
| Benchmark maturity | 28 | L0 chaotic | Gate and anomalies contradict each other |
| Remediation readiness | 74 | L3 stable | Issues are localized and mostly reversible |

## Composite Read
- Overall maturity: **L2 workable**, with two L0-L1 blockers:
  - benchmark validity
  - workflow/runtime declaration drift
