# Zera × CLI Tools — Secure Status Guide

## Audit Note

The previous version of this file exposed a full OpenRouter key in plain text.

This file must never contain live secrets again.

If a credential issue exists, record only:

- provider
- failure type
- last four characters if needed
- safe recovery steps

## Status Model

Treat this file as an operator guide, not a source of live truth.

Before acting on tool status, re-check the environment.

## Recommended Verification Commands

```bash
qwen --version
opencode --version
hermes --version
qwen auth status
hermes doctor
```

## Tool Roles

| Tool | Primary use | Validation note |
|------|-------------|-----------------|
| `qwen` | low-cost direct chat and quick tests | verify OAuth or provider auth first |
| `opencode` | fast local-style execution and experimentation | verify model availability |
| `cline` | alternative plan/act workflow | verify config before relying on it |
| `hermes` | Zera runtime host | verify provider auth, profile config, and cron wiring |

## Safe Credential Recording Format

Use this pattern only:

```text
Provider: OpenRouter
Issue: 401 unauthorized
Key fingerprint: ...70d6
Observed at: 2026-04-08
Action: rotate key or switch provider
```

## Recovery Paths

### Option 1: Qwen OAuth

```bash
qwen auth qwen-oauth
qwen auth status
```

### Option 2: Rotate OpenRouter key

Do not paste the key into documentation.

Update only the real env locations that need it.

### Option 3: Temporary fallback runtime

If Hermes provider auth is unavailable, use a fallback runtime path and record the fallback decision in operator notes, not in persona docs.

## Minimum Hygiene Rules

1. Never store live secrets in `Zera/*.md`.
2. Never commit raw keys, tokens, cookies, or session payloads.
3. Prefer fingerprints and timestamps over secret values.
4. Revalidate tool status before using historical notes.
5. Keep runtime notes operational, not dramatic.

## Zera-Relevant Checks

```bash
# quick runtime health
hermes doctor

# profile wiring
hermes profile list

# autonomous runtime
bash scripts/zera-autonomous-launcher.sh --dry-run
```

## Operator Guidance

If provider auth breaks, the right order is:

1. verify current status
2. decide whether to restore auth or switch runtime
3. update env/config only
4. keep `Zera/` docs secret-free

This keeps the section safe and portable.

*Updated: 2026-04-08*
