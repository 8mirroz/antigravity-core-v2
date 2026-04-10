---
created: 2026-04-10
updated: 2026-04-10
source: implementation
tags: [phase3, scripts, critic, validator, ready]
---

# Phase 3 - Scripts Ready ✅

**Status: Phase 3 Fully Implemented**

## Scripts Created

| Script | Path | Purpose |
|--------|------|---------|
| `critic.sh` | `scripts/critic.sh` | Basic code review + TODO detection |
| `validate.sh` | `scripts/validate.sh` | Automated test execution |

## Usage

```bash
# Critic
./scripts/critic.sh [files...] [--force]

# Validator
./scripts/validate.sh [--no-lint] [--no-tests] [--no-coverage] [--no-syntax]
```

## Complete Phase 3 Stack

### Configs (5 files)
- `phase3_integration.yaml` - Phase 3 manifest
- `critic.yaml` - Critic agent config
- `validator.yaml` - Validator agent config
- `critic-agent.yaml` - Agent profile
- `validator-agent.yaml` - Agent profile

### Workflows (2 files)
- `workflows/critic.md`
- `workflows/validate.md`

### Skills (2 skills)
- `zera-critic-review`
- `zera-validate`

### Scripts (2 files)
- `scripts/critic.sh`
- `scripts/validate.sh`

## Integration Status

| Component | Status |
|-----------|--------|
| Phase 3 manifest | ✅ |
| Critic config | ✅ |
| Validator config | ✅ |
| Agent profiles | ✅ |
| Workflows | ✅ |
| Skills | ✅ |
| CLI scripts | ✅ |
| Phase 1 integration updated | ✅ |

## Next: Activation

To activate:
1. Add to Hermes commands
2. Test on real task
3. Wire into execution_loop

## File Locations

```
antigravity-core/
  configs/
    orchestrator/
      phase3_integration.yaml  # NEW
      critic.yaml             # NEW
      validator.yaml          # NEW
    registry/
      critic-agent.yaml       # NEW
      validator-agent.yaml    # NEW
  .agent/
    workflows/
      critic.md               # NEW
      validate.md             # NEW
  scripts/
    critic.sh                 # NEW (executable)
    validate.sh               # NEW (executable)
  configs/orchestrator/phase1_integration.yaml  # UPDATED
```
