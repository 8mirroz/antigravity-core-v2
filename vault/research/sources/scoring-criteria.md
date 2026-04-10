---
created: 2026-04-08
source: zera-self-evolution
type: scoring-criteria
tags: [evolution, filtering, quality]
---

# Candidate Scoring Criteria — Zera Self-Evolution

## Scoring Matrix (0-10 each, weighted)

| Criteria | Weight | Description |
|----------|--------|-------------|
| **Relevance** | ×3 | How applicable to Zera/Antigravity Core? |
| **Novelty** | ×2 | Is this truly new or just repackaged? |
| **Quality** | ×2 | Evidence of robust implementation? |
| **Safety** | ×2 | No security/privacy risks? |
| **Simplicity** | ×1.5 | Can we integrate without major rewrite? |
| **Impact** | ×1.5 | Expected improvement magnitude |
| **Maintenance** | ×1 | Long-term maintenance burden |

## Minimum Thresholds
- Total score ≥ 50 → Auto-integrate (execute_low_risk)
- Total score 30-49 → Discuss with Artem (execute_gated)
- Total score < 30 → Reject (archive)

## Red Flags (Automatic Reject)
- Requires disabling safety mechanisms
- Modifies credential handling
- External service dependency without fallback
- Unmaintained (>6 months no commits)
- Security vulnerabilities reported
- License incompatible with our use
