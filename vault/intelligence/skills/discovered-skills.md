---
created: 2026-04-08
source: multi-agent-scan
type: skill-discovery
tags: [skills, extraction, patterns]

# Discovered Skills from Agent Repos

## NanoClaw Skills
| Skill | Description | Applicability |
|-------|-------------|---------------|
| /setup | First-time installation | 🔴 Low — already done |
| /customize | Adding channels, integrations | 🟡 Medium — for Hermes gateway |
| /debug | Container issues, logs | 🟢 High — useful for Zera |
| /update-nanoclaw | Upstream updates | 🔴 Low — not applicable |
| /qodo-pr-resolver | Fix PR review issues | 🟡 Medium — could adapt |
| /get-qodo-rules | Load org/repo rules | 🟢 High — Zera should load Antigravity rules |

## Project-Specific Skills (from CLAUDE.md/AGENTS.md)

### AXEL Dashboard (CLAUDE.md)

### RIVO CONF (AGENTS.md)

### RIVO INTRO (CLAUDE.md)

### RIVO INTRO (AGENTS.md)

### electromax (CLAUDE.md)
- | Command                  | Purpose                                                    |
- | `pnpm dev`               | Dev server                                                 |
- | `pnpm build`             | Production build                                           |
- | `pnpm lint`              | ESLint (flat config)                                       |
- | `pnpm format`            | Prettier                                                   |
- | `pnpm test`              | Vitest unit tests (single run)                             |
- | `pnpm test:unit`         | Vitest unit tests (watch mode)                             |
- | `pnpm test:e2e`          | Playwright E2E (Chromium, auto-starts dev server on :3000) |
- | `pnpm content:sync`      | Import services from XLSX                                  |
- | `pnpm content:qa`        | Promptfoo content quality gate                             |

### electromax (AGENTS.md)

### libraspace (AGENTS.md)
- // ✅ CORRECT: Public API accepts contract JSON
- // ❌ FORBIDDEN: Direct model usage

## Integration Plan
1. Map NanoClaw skills → Hermes skills
2. Map project-specific skills → Zera knowledge
3. Create unified skill registry in vault
4. Auto-discover skills from new repos (evolution pipeline)
