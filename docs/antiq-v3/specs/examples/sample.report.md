# AntiQ v3 Audit Report

Run ID: `antiq-v3-20260227-saas-001`
Profile: `saas`
Routing Source: `configs/orchestrator/router.yaml@v4.0`
Orchestration Path: `Quality Path`

## Scores
- Overall: **78.4**
- Hierarchy Clarity: **80.0**
- Signup Friction: **72.5**
- Feature Discoverability: **82.7**

## Findings
1. `F-001` (P1) Primary CTA competes with secondary actions.
2. `F-002` (P2) Signup form requests non-essential fields too early.

## Recommendations
1. `R-001` High: Refactor hero information hierarchy and enforce a single primary conversion path.
2. `R-002` Medium: Streamline first-step signup and move profile enrichment after activation.

## Determinism
- Hash: `e38a3fe2f7e625925edcc7484be194797de941cb89ac203a9d101de2c49e5a2b`
- Schema Version: `v3.0.0`
- Rules: sort findings, sort recommendations, round scores, canonical JSON, SHA-256.

## Artifact Convention
- `logs/antiq-v3/runs/antiq-v3-20260227-saas-001/result.json`
- `logs/antiq-v3/runs/antiq-v3-20260227-saas-001/report.md`
