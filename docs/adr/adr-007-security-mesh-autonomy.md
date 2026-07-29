# ADR-007: Bounded Security Mesh Autonomy

## Status

Accepted

## Decision

Security tools are selected through `configs/security/security-mesh.json` and
executed through `agent_os.security_mesh`, never through an agent-composed shell
command. The executor accepts only registered scanner IDs and source roots that
resolve inside the repository.

The configured Wiki-Core path is aligned with the populated Obsidian vault at
`repos/data/knowledge/knowledge/wiki-core`; the previous bootstrap path only
contained placeholders and made the operational playbook undiscoverable.

The offline `static_pr` phase is autonomous and read-only. Dynamic target scans
and AI red-team runs require a recorded approved ticket. Pentest tooling requires
both approval and live human supervision; it cannot be executed autonomously.

## Consequences

- Agents can run baseline scans without waiting for an operator when the target
  and phase are registered.
- Outbound network, external targets, credential access, production mutation,
  and destructive actions remain outside the autonomous surface.
- Scanner installation and offline vulnerability databases are operational
  prerequisites; missing binaries or caches fail explicitly.
