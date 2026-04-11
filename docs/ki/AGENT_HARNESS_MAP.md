---
status: canonical
owner: agent-os
source: https://openai.com/ru-RU/index/harness-engineering/
updated: 2026-04-08
---

# Agent Harness Map

Короткая карта для agent-first работы в Antigravity Core. Это не замена `RULES.md`;
это слой progressive disclosure: агент начинает отсюда и открывает только нужные
источники глубже.

## Entry Points

- Global rules: `RULES.md` (human index) + `configs/rules/rules.registry.yaml` (machine manifest), затем `configs/rules/WORKSPACE_STANDARD.md` и `configs/rules/AGENT_ONLY.md`.
- Routing: `configs/orchestrator/router.yaml`, `configs/orchestrator/models.yaml`, `repos/packages/agent-os/src/agent_os/model_router.py`.
- Completion: `configs/orchestrator/completion_gates.yaml`.
- Skills/workflows catalog: `configs/orchestrator/catalog.json`, `docs/ki/ANTIGRAVITY_ATLAS.md`, `scripts/internal/re_catalog.py`.
- Context pack API: `repos/packages/agent-os/src/agent_os/registry.py`.
- Observability: `configs/tooling/trace_schema.json`, `repos/packages/agent-os/scripts/trace_validator.py`, `repos/packages/agent-os/scripts/trace_metrics_materializer.py`.
- Evaluation: `configs/tooling/evaluation-harness.yaml`, `configs/tooling/benchmark_suite.json`, `repos/packages/agent-os/scripts/swarmctl.py benchmark`.
- Feedback loop: `configs/tooling/background_jobs.yaml`, `configs/tooling/autonomy_policy.yaml`.

## Harness Rules

- Keep root instructions short. Do not turn `RULES.md` into a long manual; use repo-local docs as the system of record.
- Prefer mechanical invariants over prose-only guidance: tests, config validation, trace validation, benchmark cases, catalog link checks.
- For C1-C3, preserve fast paths and avoid mandatory worktree evidence unless a task is risky.
- For C4-C5, require isolated worktree expectation plus validation/review/audit evidence before completion.
- Treat missing or stale docs as drift signals. The gardening loop should report and queue review, not silently rewrite governance.
- Keep every external idea grounded in versioned repo artifacts before asking agents to rely on it.

## Expected Evidence

- Validation evidence: test output, smoke-check output, trace validator result, benchmark case result, or browser/runtime proof.
- Review evidence: human or agent review summary with actionable issues resolved or explicitly deferred.
- Audit evidence: policy/risk/source-trust check for C5 or external/high-blast-radius work.
- Gardening evidence: stale path, stale status, missing cross-reference, or mismatch between catalog and filesystem.

## Non-Goals

- Do not add root-level `AGENTS.md` without explicit owner approval.
- Do not replace `UnifiedRouter`, `AssetRegistry`, trace schema, or benchmark pipeline with a parallel harness.
- Do not use harness gardening to loosen approval, budget, or safety constraints.
