---
description: Capture and promote proven builds/settings/algorithms into Build Memory Library
---

# Build Memory Capture Workflow (Agent OS v3)

**Goal:** превратить удачный результат работы агентов в повторно используемую запись библиотеки лучших решений.

## Trigger
- Successful `C3+` task with measurable outcome
- New multi-model combo/settings/algorithm that outperformed baseline
- Stable pattern observed across repeated tasks

## Inputs
- Trace evidence (`configs/tooling/trace_schema.json` / `AGENT_OS_TRACE_FILE`)
- Metrics (`docs/ki/METRICS_DASHBOARD_V1_RU.md`)
- KI retro (`docs/ki/...`)
- Pattern capture (`docs/patterns/...`)

## Steps
1. Create/prepare entry JSON from template:
```bash
python3 repos/packages/agent-os/scripts/build_memory_library.py copy-template --out sandbox/build_memory_entry.json
```
2. Fill entry metadata, models, settings, evidence, scores, links.
3. Register entry:
```bash
python3 repos/packages/agent-os/scripts/build_memory_library.py register --entry-file sandbox/build_memory_entry.json
```
4. Rebuild indexes:
```bash
python3 repos/packages/agent-os/scripts/build_memory_library.py rebuild-index
```
5. Sync top entries into runtime memory (optional):
```bash
python3 repos/packages/agent-os/scripts/build_memory_library.py sync-memory-store --top-n 20
```

## Guardrails
- No secrets in entry JSON
- Scores must be evidence-backed (or explicitly marked candidate)
- Project-specific entries use `scope=project` + `project_slug`
- Global entries should be reusable and not tied to one client context

