# Risk Register — Hermes + Zera Stabilization

**Date:** 2026-04-10
**Post-Remediation State**

## Risks Remaining

| ID | Risk | Severity | Likelihood | Blast Radius | Mitigation | Status |
|---|---|---|---|---|---|---|
| R-001 | Persona docs not loaded at runtime | Critical | Certain | All Zera behavior claims | Prompt assembly pipeline | Open |
| R-002 | Memory policy bypassed | High | Certain | Cross-session contamination | MemoryPolicyLayer integration | Open |
| R-003 | External cron uncontrolled | High | Likely | Unaudited behavior changes | Import or quarantine | Open |
| R-004 | No eval suite mode coverage | High | Certain | Persona drift undetected | Author mode-specific tests | Open |
| R-005 | Zera skills not published | Medium | Certain | Skills invisible to runtime | Run publish-skills | Open |
| R-006 | Mode router missing 2 modes | Medium | Certain | `critique`/`strategize` never activated | Add modes to zera_mode_router.json | Open |
| R-007 | No context budget management | Medium | Likely | Context overflow risk | Add budget tracker | Open |
| R-008 | No provider factories for hermes/21st | Medium | Certain | Config declarations without implementation | Create factories or remove | Open |

## Risks Resolved

| ID | Risk | Resolution |
|---|---|---|
| R-RES-001 | Benchmark produces contradictory signals | ✅ Fixed — canonical coverage, provenance classification |
| R-RES-002 | MCP validator false-green | ✅ Fixed — exits non-zero on failures |
| R-RES-003 | Success-washing in runtime | ✅ Fixed — honest lifecycle events |
| R-RES-004 | Provider registration drift | ✅ Fixed — parity_ok: true |
| R-RES-005 | Trace schema drift | ✅ Fixed — v2.1 covers all emitted events |
| R-RES-006 | Workflow dangling references | ✅ Verified — 0 dangling refs |

## Summary

- **Open risks:** 8 (1 critical, 3 high, 4 medium)
- **Resolved risks:** 6 (all truth-layer blockers)
- **Net improvement:** 6 critical/high risks eliminated, 8 remaining require architectural work
