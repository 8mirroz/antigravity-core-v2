---
title: Governance Ownership Matrix
created: 2026-04-23
tags:
  - governance
  - ownership
  - architecture
---

## Canonical ownership map

| Artifact | Type | Owner | Updated by | Verification rule |
|----------|------|-------|------------|-------------------|
| `configs/orchestrator/router.yaml` | Source of truth / SoT | Dev Team – Core | `make doctor`‑router | **Router‑Doctor** validates presence of all `tier` objects, **semantic schema** (`router_schema.yaml`), and that each `runtime` reference exists in `configs/orchestrator/runtimes.yaml`. |
| `configs/rules/rules.registry.yaml` | Machine manifest | Dev Team – Rules | `make doctor`‑rules | **Rules‑Doctor** checks `priority` monotonicity, consumer existence, required flag consistency, and that deprecated rules have a `fallback_rule_id`.
| `configs/tooling/runtime_providers.json` | Source of truth | Ops Team | `make doctor`‑runtime | **Runtime‑Doctor** ensures JSON schema compliance, uniqueness of provider IDs, and existence of referenced binaries in `configs/orchestrator/runtimes.yaml`.
| `configs/registry/indexes/skills.index.yaml` | Compiled manifest | Skill Ops | `make doctor`‑skills | **Skill‑Doctor** verifies checksum, version bumping policy, and that all listed skill paths exist.
| `configs/orchestrator/completion_gates.yaml` | DoD definition | QA Team | `make doctor`‑gates | **Gates‑Doctor** parses `block_completion_until` strings, validates `severity` tags, and checks each `accept_*` artifact path for existence.
| `docs/ki/` | Knowledge artifacts | Knowledge Curator | Continuous revision | Diff‑based sync checker that bans orphaned or duplicate entries.

### What changes to trigger a re‑run?
- Edit any of the listed files -> triggers `make doctor` + `make test‑governance`.
- Add a new rule entry → must be reflected in the `rules.registry.yaml` and `rules/ENTRY.md`.
- Register a new skill -> contribute a `SKILL.md` and update `skills.index.yaml`.

### How errors are handled
- **Hard‑fail** (`critical`) – early exit, team notification via digest.
- **Soft‑fail** (`high`/`medium`) – printed to `stderr`, scheduling of a workflow to remediate.
- **Advisory** – logged for future review.

*This document lives under the official repo, thus any change is version‑controlled and auditable.*
