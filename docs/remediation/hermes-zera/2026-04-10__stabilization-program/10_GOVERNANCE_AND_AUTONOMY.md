# Governance and Controlled Autonomy

**Date:** 2026-04-10
**Phase 8 Report**

## Governance Gates Defined

6 gates are now active or tracked:

| Gate | Enforced By | Status |
|---|---|---|
| Benchmark canonical coverage | `analyze_benchmark.py` | ✅ Active |
| Provider parity | `RuntimeRegistry.provider_parity_report()` | ✅ Active |
| Workflow integrity | `check_workflow_integrity.py` | ✅ Active |
| Persona enforcement | `check_persona_enforcement.py` | ✅ Active |
| MCP validator | `test_mcp_profiles.py` | ✅ Active |
| Trace schema compliance | Manual audit | ⚠️ Manual |

## Autonomy Ladder

Current state: **Level 0 — Supervised** (human approves every action)

| Level | Description | Minimum Score | Requirements | Current |
|---|---|---|---|---|
| L0 | Supervised | 0 | — | ✅ Current |
| L1 | Bounded automation | 65 | Benchmark ≥ L2, Runtime ≥ L2, Observability ≥ L2 | ❌ Missing persona + memory |
| L2 | Delegated execution | 75 | All domains ≥ L2 | ❌ Not yet |
| L3 | Scheduled loops | 85 | All domains ≥ L3 | ❌ Not yet |
| L4 | Adaptive semi-autonomy | 90 | L4 production-grade | ❌ Not yet |

## External Governance

5 external surfaces identified, none yet absorbed:

| Surface | Risk | Recommended Action |
|---|---|---|
| `~/.hermes/profiles/antigravity/config.yaml` | Medium | Import critical fields or add doctor check |
| `~/.gemini/antigravity/mcp_config.json` | Medium | Document as external dependency |
| `~/.hermes/profiles/zera/cron/jobs.json` | High | Import into background_jobs.yaml or quarantine |
| `~/.hermes/profiles/zera/cron/*.json` | High | Catalog each job, decide import vs quarantine |
| `~/.hermes/profiles/zera/system_prompt.md` | Critical | Import into runtime prompt assembly |

## Maintenance Cadence

| Check | Trigger | Frequency |
|---|---|---|
| Benchmark rerun | Routing/provider/analyzer change | Per change |
| Persona eval rerun | Persona/eval/mode-router change | Per change |
| Memory contamination check | Memory policy change | Per change |
| Tool contract rerun | Tool/MCP config change | Per change |
| Full audit | Quarterly or after C4-C5 changes | Quarterly |
| Doctor checks | Pre-commit / CI | Continuous |

## Risk Assessment

- **Autonomy expansion blocked:** System does not meet L1 thresholds (persona + memory gaps)
- **No uncontrolled autonomy path:** Growth requires score thresholds and domain maturity
- **External surfaces remain uncontrolled:** Must be governed before autonomy increases
