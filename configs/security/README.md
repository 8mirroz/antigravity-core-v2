# AetherForge Security Mesh

This directory is the policy source of truth for security-capability selection.
It is intentionally not a generic shell-command registry.

- `security-mesh.json` registers targets, phases, and scanner identities.
- `semgrep-rules.yml` contains offline rules used by the autonomous baseline.

## Autonomy boundary

`static_pr` is an offline, read-only phase. Agents may plan and run it for a
registered target through `python -m agent_os.security_mesh` under the
`security-mesh-local` runtime profile.

`staging_api` and `ai_red_team` require an approved ticket and a future,
explicitly registered network target. `authorized_pentest` is additionally
human-supervised; it is never eligible for autonomous execution.

Do not add an executable or target here without updating the ADR, policy tests,
and the Wiki-Core playbook.
