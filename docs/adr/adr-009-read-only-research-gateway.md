# ADR-009: Read-Only Research Gateway

- **Status:** Accepted
- **Date:** 2026-07-29

## Decision

Agent OS accesses public-web research only through the internal Scrapling-backed
MCP gateway. The gateway has a config-owned host allowlist, blocks local and
literal non-public targets, validates redirects, honours `robots.txt`, applies
response/page/depth/rate limits, and returns citable evidence without durable
storage. Suspicious instruction-like content is omitted from evidence and
reported only as a warning.

DeerFlow is a disabled staging-only runtime provider. It has no transport or
execution path until a separately reviewed Linux staging adapter is approved.

## Consequences

- Agents cannot use direct upstream Scrapling MCP, browser stealth, proxies,
  authentication, CAPTCHA handling, filesystem writes, or memory promotion.
- New hosts require an approved configuration change; an agent cannot expand
  its own web permissions.
- RAGFlow, Pipecat, Dyad, Goose, 9Router, and Daytona are out of scope for this
  release.
