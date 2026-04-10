---
created: 2026-04-08
source: ~/NanoClaw/nanoclaw
type: agent-system
tags: [agent, nanoclaw, claude, swarm, ollama]

# NanoClaw — Personal Claude Agent System

## Architecture
- Single Node.js process with skill-based channel system
- Channels (WhatsApp, Telegram, Slack, Discord, Gmail) self-register at startup
- Messages route to Claude Agent SDK running in containers (Linux VMs)
- Each group has isolated filesystem and memory

## Key Components
| Component | File | Purpose |
|-----------|------|---------|
| Orchestrator | `src/index.ts` | State, message loop, agent invocation |
| Channel Registry | `src/channels/registry.ts` | Self-registration at startup |
| IPC | `src/ipc.ts` | IPC watcher and task processing |
| Router | `src/router.ts` | Message formatting and outbound routing |
| Container Runner | `src/container-runner.ts` | Spawns agent containers with mounts |
| Task Scheduler | `src/task-scheduler.ts` | Runs scheduled tasks |
| Database | `src/db.ts` | SQLite operations |
| Group Memory | `groups/{name}/CLAUDE.md` | Per-group isolated memory |

## Groups
- `global` — system-wide config
- `main` — primary agent group
- `telegram_main` — telegram channel group

## Swarm Config (Mac Mini M1 16GB)
Priority: FREE Cloud (OpenRouter) → Local Ollama (Metal) → Paid Cloud

### Free Models for Swarm
| Role | Model | Params | Context |
|------|-------|--------|---------|
| Orchestrator | qwen/qwen3-coder:free | ~50B | 262K |
| Router | nvidia/nemotron-nano-9b-v2:free | 9B | 128K |
| Coder | qwen/qwen3-coder:free | ~50B | 262K |
| Reviewer | nvidia/nemotron-3-super-120b-a12b:free | 120B | 262K |
| Fallback | openrouter/free | Auto | 200K |

### Local Ollama Models
| Model | Size | Purpose |
|-------|------|---------|
| qwen3-main:8b | 5.2 GB | Primary orchestrator |
| qwen3-router:1.7b | 1.4 GB | Task routing |
| qwen3-worker:4b | 2.5 GB | Worker tasks |
| deepseek-r1:7b | 4.7 GB | Code/review |
| gemma3:4b | 3.3 GB | Backup |

## Skills
| Skill | When |
|-------|------|
| /setup | First-time installation |
| /customize | Adding channels, integrations |
| /debug | Container issues, logs |
| /update-nanoclaw | Bring upstream updates |
| /qodo-pr-resolver | Fetch and fix PR review issues |
| /get-qodo-rules | Load org/repo coding rules |

## Relevance to Zera
- Container-based agent isolation pattern
- Channel self-registration → can adapt to Hermes skills
- Swarm with free models → same approach for Antigravity Core
- Per-group memory → similar to Zera's vault structure
- Ollama local fallback → same pattern for Hermes
