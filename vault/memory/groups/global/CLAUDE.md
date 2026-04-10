---
created: 2026-04-08
group: global
type: group-memory
tags: [global, cross-project, agent-ecosystem]
---

# Global — Cross-Project Agent Intelligence

## Known Agent Systems
| System | Type | Location | Status |
|--------|------|----------|--------|
| NanoClaw | Claude Agent SDK | ~/NanoClaw/nanoclaw/ | ✅ Indexed |
| Antigravity Core | Multi-agent platform | ~/antigravity-core-v5-refactor/ | ✅ Active |
| Hermes Agent | CLI agent | ~/.hermes/ | ✅ Active (Zera) |
| Qwen CLI | Coding agent | ~/.qwen/ | ✅ Configured |
| OpenClaw | Agent harness | Research | ✅ Known |
| Claude-Swarm | Swarm agent | Research | ✅ Known |

## Swarm Patterns (6 total)
1. Model Tier Routing — cheap→routing, balanced→planning, premium→review
2. Container Isolation — each agent in isolated VM
3. Channel Self-Registration — auto-discover capabilities
4. Free-First + Local Fallback — OpenRouter→Ollama→Paid
5. Group-Based Memory — isolated memory per context
6. Scheduled Tasks — cron-based with retry+backoff

## Research Repos (20+)
- Piebald-AI/claude-code-system-prompts
- AndyMik90/Auto-Claude
- parruda/Claude-Swarm
- smtg-ai/Claude-Squad
- SuperClaude-Org/SuperClaude_Framework
- revfactory/harness
- Plus 14 more

## Integration Priority
- P0: Free model routing, group memory, Ollama fallback
- P1: Channel registration, container isolation, role mapping
- P2: Auto-discovery, swarm pattern application
