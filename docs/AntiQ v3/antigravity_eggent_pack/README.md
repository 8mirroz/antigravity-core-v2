Antigravity + Eggent Orchestration Pack

Contents:
- Routing matrix and escalation rules
- Prompts for supervisor and worker agents
- Agent loop config
- Memory structure
- Design agent (UI/UX + Motion + 3D)

Compatibility (MVP):
- Primary runtime source-of-truth remains `configs/orchestrator/router.yaml` + `configs/orchestrator/models.yaml`
- This pack is used as a compatibility profile by `agent-os`
- No direct runtime dependency on upstream `https://github.com/eggent-ai/eggent`

Quickstart (agent-os):
0) One-command auto flow
```bash
python3 repos/packages/agent-os/scripts/swarmctl.py eggent-auto --task-spec task-spec.json
```
1) Route a TaskSpec
```bash
python3 repos/packages/agent-os/scripts/swarmctl.py eggent-route --task-spec task-spec.json
```
2) Compute escalation transition
```bash
python3 repos/packages/agent-os/scripts/swarmctl.py eggent-escalate --task-spec task-spec.json --signals "build_failed" --attempts-worker 3 --attempts-specialist 0
```
3) Route design contour task
```bash
python3 repos/packages/agent-os/scripts/swarmctl.py eggent-design-route --task-spec task-spec-ui.json
```
4) Validate pack integration profile
```bash
python3 repos/packages/agent-os/scripts/swarmctl.py eggent-validate
```

Optional: override pack root on any `eggent-*` command:
```bash
python3 repos/packages/agent-os/scripts/swarmctl.py eggent-route --pack-root /abs/path/to/antigravity_eggent_pack --task-spec task-spec.json
```

Memory namespaces:
- `eggent:runs:*`
- `eggent:escalation:*`
- `eggent:design:*`

How to use (integration):
1) Connect router to your task classifier
2) Mount `/agent_memory` into Eggent-compatible context if needed
3) Assign cheap models to worker pool
4) Allow strong model only on escalation
5) Run agent loop via CI or background service

MVP limitations:
- This pack does not replace `agent-os` v4 router configs
- Design contour is enforced via dedicated CLI route (`eggent-design-route`)
- Full upstream Eggent runtime coupling is intentionally deferred
