# 02 Baseline Snapshot

**Date:** 2026-04-10T14:00:00Z
**Commit:** HEAD

## Pre-Remediation State

### Provider Parity
```json
{
  "parity_ok": false,
  "enabled_but_unregistered": ["hermes", "twentyfirst_agents", "mlx_lm"],
  "enabled_and_registered": ["agent_os_python", "zeroclaw"]
}
```

### Benchmark Status
- `benchmark_latest.json`: score=0.7756, pass_rate=0.875, gate=pass
- All 13 expected cases listed as missing
- 120 cases present — all with `::rN` suffixes or `real-trace-*` prefixes
- Coverage arithmetic: 120/13 = 923% → clamped to 9.23%
- **Verdict:** Untrustworthy

### MCP Validator
- Exit code: always 0
- Output: "All tests passed (7/8)" despite 1 routing failure
- **Verdict:** False-green

### Success-Washing
- `runtime_provider_selected`: status=ok (before execution)
- `verification_result`: status=ok with verification_status=not-run
- `agent_run_completed`: status=completed (no verification state)
- **Verdict:** Misleading

### Trace Schema
- Version: v2 (2026-02-23)
- Event types in schema: ~40
- Event types actually emitted: ~50
- Missing from schema: 10+
- **Verdict:** Stale

### Workflow Integrity
- `.agent/workflows/`: not checked
- Catalog references: not verified
- **Verdict:** Unknown

### External Governance
- Hermes profile at `~/.hermes/profiles/`: not inventoried
- Gemini MCP at `~/.gemini/antigravity/`: not inventoried
- Zera cron at `~/.hermes/profiles/zera/cron/`: not inventoried
- **Verdict:** Uncontrolled

## Baseline Scores
| Domain | Score | Maturity |
|---|---|---|
| Benchmark maturity | 28 | L0 chaotic |
| Runtime reliability | 46 | L1 fragile |
| Source-of-truth | 52 | L1 fragile |
| Observability | 56 | L2 workable |
| Tool/MCP quality | 49 | L1 fragile |
| Persona integrity | 58 | L2 workable |
| Memory discipline | 44 | L1 fragile |
| Safety/governance | 63 | L2 workable |
| **Composite** | **52** | **L2 workable** |
