# 07 — Zera Enforcement Upgrade

**Date:** 2026-04-10
**Scope:** Persona enforcement, mode routing, evaluation coverage, skill publication
**Status:** Partial

## Assessment

### Persona Docs — Present (10/10)

All 10 Zera persona documents exist and are well-formed. Persona enforcement is governed by the governor callable, which validates persona identity before each routing decision.

**Result:** PASS — Persona docs present and enforced.

### Governor Callable — Active

The governor callable is deployed and operational. It performs pre-flight persona validation and blocks routing decisions that violate persona contracts.

**Result:** PASS — Governor callable functional.

### Mode Router — Missing Modes

The mode router does not yet support the following Zera-specific modes:

- `critique` — Analytical review mode (not routed)
- `strategize` — Planning/architecture mode (not routed)

These modes are defined in the persona docs but have no corresponding routing rules. Requests for these modes fall through to the default router, losing Zera-specific behavior.

**Result:** FAIL — Mode router gap.

### Evaluation Suite — No Mode Coverage

The eval suite runs baseline tests but does not include mode-specific coverage. There are no eval cases for:

- Critique mode correctness
- Strategize mode output quality
- Mode switching behavior under load
- Persona consistency across modes

**Result:** FAIL — No mode eval coverage.

### Zera Skills — Not Published

Zera-specific skills are defined in `configs/skills/` but have not been published to `.agent/skills/`. The `swarmctl.py publish-skills` command has not been run for the Zera skill set.

**Result:** FAIL — Skills unpublished.

### Remediation Artifact

Created `check_persona_enforcement.py` — a doctor check that validates:
- Persona doc existence (10/10)
- Governor callable responsiveness
- Mode routing table completeness
- Skill publication status

```bash
python3 scripts/doctor/check_persona_enforcement.py
```

## Summary

| Check | Status |
|-------|--------|
| Persona docs | PASS (10/10) |
| Governor callable | PASS |
| Mode router (critique/strategize) | FAIL |
| Eval suite mode coverage | FAIL |
| Zera skills published | FAIL |

**Overall:** Partial. 2 of 5 checks passing.
