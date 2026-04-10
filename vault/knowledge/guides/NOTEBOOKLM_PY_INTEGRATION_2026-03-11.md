# NotebookLM Py Integration Guide (Antigravity Core)

Date: 2026-03-11  
Status: implemented (core CLI lane, production baseline)

## 1. Scope

This guide integrates `notebooklm-py` as a core CLI lane for `agent-os` workflows.

Primary goals:
- env-first authentication for CI-safe operation;
- deterministic version pin and bootstrap process;
- doctor/smoke diagnostics for operational readiness;
- production usage patterns for Research -> Artifacts pipelines.

## 2. Integration Artifacts

- Config: `configs/tooling/notebooklm_integration.json`
- Router templates: `configs/tooling/notebooklm_agent_router_templates.json`
- Bootstrap: `repos/packages/agent-os/scripts/notebooklm_bootstrap.sh`
- Doctor: `repos/packages/agent-os/scripts/notebooklm_doctor.py`
- Router packet generator: `repos/packages/agent-os/scripts/notebooklm_router_prompt.py`
- Swarmctl commands:
  - `python3 repos/packages/agent-os/scripts/swarmctl.py notebooklm-doctor`
  - `python3 repos/packages/agent-os/scripts/swarmctl.py notebooklm-smoke`
  - `python3 repos/packages/agent-os/scripts/swarmctl.py notebooklm-router-prompt`

## 3. Auth Model (env-first)

Auth precedence policy:
1. `--storage`
2. `NOTEBOOKLM_AUTH_JSON`
3. `NOTEBOOKLM_HOME/storage_state.json`

Policy:
- CI: use `NOTEBOOKLM_AUTH_JSON` only.
- Local: use `NOTEBOOKLM_HOME` isolation + `notebooklm login`.

Recommended envs in `.env`:
- `NOTEBOOKLM_AUTH_JSON=`
- `NOTEBOOKLM_HOME=`
- `NOTEBOOKLM_LOG_LEVEL=WARNING`
- `NOTEBOOKLM_DEFAULT_RETRY=3`
- `NOTEBOOKLM_DEFAULT_TIMEOUT=300`

## 4. Secure Setup

1. Install pinned runtime:
```bash
bash repos/packages/agent-os/scripts/notebooklm_bootstrap.sh
```

2. Validate integration:
```bash
python3 repos/packages/agent-os/scripts/swarmctl.py notebooklm-doctor --json
python3 repos/packages/agent-os/scripts/swarmctl.py notebooklm-doctor --extended-test
```

3. Run smoke checks:
```bash
python3 repos/packages/agent-os/scripts/swarmctl.py notebooklm-smoke --json
```

4. Optional e2e smoke (creates notebook and artifacts):
```bash
python3 repos/packages/agent-os/scripts/swarmctl.py notebooklm-smoke \
  --e2e --cleanup --retry 3 --timeout 240 --json
```

## 5. Best Configs (baseline)

- Pin version: `notebooklm-py==0.3.5`.
- Python lane: `python3.12`.
- Install extras: `browser,cookies` (includes `rookiepy` for browser session capture).
- Reliability:
  - use `--retry 3..5` on `generate *` commands;
  - use deep research in non-blocking mode for agent workflows.
- Observability:
  - default `NOTEBOOKLM_LOG_LEVEL=WARNING`;
  - set `DEBUG` only during diagnostics.

## 5.1 Router Workflow Improvements (Integrated)

The dialog-proposed \"router prompt\" approach is integrated as a structured packet generator.

Improvements over ad-hoc prompts:
- state-machine packet with explicit states and exit criteria;
- enforced human checkpoints between phases (`Approve? y/n/next`);
- anti-hallucination gate (`source-grounded only`, `NEED_INPUT` on missing evidence);
- deterministic command sequence for each workflow;
- parallel-safe guidance (explicit IDs and isolated `NOTEBOOKLM_HOME`).

Generate packet:
```bash
python3 repos/packages/agent-os/scripts/swarmctl.py notebooklm-router-prompt \
  research_artifacts "analyze market trends for AI coding tools" --json
```

Available workflows:
- `research_artifacts` (deep research to artifacts)
- `ide_assist` (docs-to-implementation guidance)
- `debug_triage` (logs/issues to root-cause and fix plan)

## 6. Production Use Cases

### Use Case A: Research -> Podcast (agent-safe)

```bash
notebooklm create "Climate Research"
notebooklm source add "https://en.wikipedia.org/wiki/Climate_change"
notebooklm source add-research "climate policy 2025" --mode deep --no-wait
notebooklm research wait --import-all --timeout 300
notebooklm generate audio "Focus on policy trade-offs" --format debate --wait --retry 3
notebooklm download audio ./climate-policy.mp3 --latest --force
```

### Use Case B: Research -> Briefing Report

```bash
notebooklm create "AI Policy Brief"
notebooklm source add-research "AI safety regulation comparison" --mode deep --no-wait
notebooklm research wait --import-all --timeout 300
notebooklm generate report --format briefing-doc --wait --retry 3
notebooklm download report ./ai-policy-brief.md --latest --force
```

### Use Case C: Study Pack Generation

```bash
notebooklm create "Exam Prep"
notebooklm source add ./textbook.pdf
notebooklm generate quiz --difficulty hard --quantity more --wait --retry 3
notebooklm generate flashcards --wait --retry 3
notebooklm download quiz ./quiz.md --format markdown --latest --force
notebooklm download flashcards ./cards.json --format json --latest --force
```

## 7. Parallel Agent Safety Rules

- Do not rely on shared `notebooklm use` context in parallel runs.
- Always pass explicit notebook/artifact IDs.
- Isolate concurrent workers with unique `NOTEBOOKLM_HOME`.

Example:
```bash
export NOTEBOOKLM_HOME=/tmp/notebooklm-agent-a
notebooklm list
```

## 8. Troubleshooting Quick Reference

1. Auth failures / Browser session capture:
```bash
# New in 0.3.5: login via browser cookies (Chrome/Firefox/etc)
notebooklm login --browser-cookies chrome
notebooklm auth check
```
If cookies expired, rerun login.

1.1. Profile Management:
```bash
# List and switch profiles
notebooklm profile list
notebooklm profile switch "work"
```

2. Browser profile reset / Internal Doctor:
```bash
# Use internal doctor for auto-fixes
notebooklm doctor --fix
```

3. Rate limits / RPC throttle:
- increase retries (`--retry 5`)
- reduce request burst and add delays between intensive operations
- run deep research with `--no-wait` and wait in a separate task

## 9. Legacy Fallback Strategy

Primary lane: `notebooklm-py` CLI/Python integration.

Fallback lane (kept for compatibility):
- `repos/skills/antigravity-awesome-skills/skills/notebooklm/SKILL.md`

No replacement/removal is done in this iteration; legacy skill remains as operational fallback.
