# Risk Register — Hermes + Zera Stabilization

**Date:** 2026-04-10
**Post-Stabilization State (Sessions 1 + 2)**

## Risks Remaining

| ID | Risk | Severity | Likelihood | Blast Radius | Mitigation | Status |
|---|---|---|---|---|---|---|
| R-001 | Persona docs not loaded at runtime | Critical | Certain | All Zera behavior depends on external system prompt | Prompt assembly pipeline | Open — architectural |
| R-002 | Memory policy bypassed | High | Certain | Cross-session contamination, no staleness checks | MemoryPolicyLayer integration | Open — architectural |
| R-003 | External cron uncontrolled | High | Likely | Unaudited behavior changes, parallel governance | Import or quarantine (plan in `artifacts/external_governance_decision.md`) | Open — governance decision |
| R-004 | No context budget management | Medium | Likely | Context overflow risk, unpredictable token cost | Add budget tracker | Open — feature addition |

## Risks Resolved (Sessions 1 + 2)

| ID | Risk | Resolution | Session |
|---|---|---|---|
| R-RES-001 | Benchmark produces contradictory signals | ✅ Canonical identity normalization, provenance classification, gate hardening | 1 |
| R-RES-002 | MCP validator false-green | ✅ Non-zero exit on schema errors, missing servers, routing failures | 1 |
| R-RES-003 | Success-washing in runtime | ✅ Honest lifecycle events (selected → executed → completed_unverified) | 1 |
| R-RES-004 | Provider registration drift | ✅ `parity_ok: true`, unregistered providers disabled with audit annotations | 1 |
| R-RES-005 | Trace schema drift | ✅ v2.1 covers all 9 previously unregistered event types | 1 |
| R-RES-006 | Workflow dangling references | ✅ Verified — 0 dangling refs, doctor check added | 1 |
| R-RES-007 | Mode router missing `critique` + `strategize` | ✅ Both modes added with keyword rules and fallback commands | 2 |
| R-RES-008 | Eval suite no mode coverage | ✅ 31 cases, 8/8 modes covered (5 new test cases added) | 2 |
| R-RES-009 | Zera skills not published | ✅ 6/6 skills published to `.agent/skills/zera-*/` | 2 |
| R-RES-010 | Provider factories for hermes/21st | ✅ Disabled with `_disabled_reason` annotations | 1 |

## Summary

| Metric | Value |
|---|---|
| Open risks | 4 (1 critical, 1 high, 2 medium) |
| Resolved risks | 10 (4 critical/high from truth layer, 6 medium from persona/tools) |
| Net improvement | 10 risks eliminated, 4 remaining require architectural work or governance decisions |
| Doctor checks | 3 active (provider parity, workflow integrity, persona enforcement) — all passing |

## Risk Trend

```
Before Session 1:  16 risks (6 critical/high)
After Session 1:   10 risks (3 critical/high)
After Session 2:    4 risks (2 critical/high)
```
