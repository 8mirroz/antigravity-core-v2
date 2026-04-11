---
status: canonical
owner: agent-os
updated: 2026-04-12
---

# RULES Entry Architecture Audit (2026-04-12)

## Decision

`RULES.md` is retained as a human entrypoint, but machine consumers must treat
`configs/rules/rules.registry.yaml` as canonical.

## Why

- Runtime/orchestration loaders rely on YAML/JSON control-plane configs, not on parsing `RULES.md`.
- Catalog indexing previously used filesystem scan order and did not encode rule metadata.
- `RULES.md` order drifted vs actual `configs/rules/*.md` inventory.

## Implemented Changes

1. Added `configs/rules/rules.registry.yaml`:
   - canonical order, statuses, consumers, dependencies, loader scopes.
2. Updated `RULES.md`:
   - explicitly human index, points to machine manifest, aligned read order.
3. Updated `scripts/internal/re_catalog.py`:
   - uses registry-first rule ingestion; legacy filesystem scan as fallback.
4. Added `scripts/re_catalog.py`:
   - compatibility wrapper to `scripts/internal/re_catalog.py`.
5. Added `scripts/validation/check_rules_registry.py`:
   - validates registry structure, file existence, and RULES.md parity.
6. Updated `AGENTS.md` and `docs/ki/AGENT_HARNESS_MAP.md`:
   - reflect human/machine split and canonical re-catalog path.

## Validation

```bash
python3 scripts/validation/check_rules_registry.py --json
python3 scripts/re_catalog.py --dry-run
python3 scripts/re_catalog.py
python3 repos/packages/agent-os/scripts/swarmctl.py doctor --json
```

## Canonical Model

- Human index: `RULES.md`
- Machine manifest: `configs/rules/rules.registry.yaml`
- Catalog projection: `configs/orchestrator/catalog.json`
- Runtime policy: `configs/orchestrator/*.yaml`, `configs/global/*.yaml`, `configs/tooling/*.json|yaml`
