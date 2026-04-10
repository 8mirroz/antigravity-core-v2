---
created: 2026-04-08
source: multi-agent-scan
type: role-registry
tags: [roles, agents, patterns, extraction]

# Unified Agent Role Registry

## Roles from Antigravity Core
| Role | Contract | Purpose |
|------|----------|---------|
| architect | configs/orchestrator/role_contracts/ | System architecture, planning |
| council | configs/orchestrator/role_contracts/ | High-stakes decisions |
| design_lead | configs/orchestrator/role_contracts/ | UI/UX direction |
| engineer | configs/orchestrator/role_contracts/ | Implementation |
| orchestrator | configs/orchestrator/role_contracts/ | Task routing, coordination |
| reviewer | configs/orchestrator/role_contracts/ | Code review, quality |
| routine_worker | configs/orchestrator/role_contracts/ | Repetitive tasks |

## Roles from NanoClaw
| Role | Model | Purpose |
|------|-------|---------|
| Orchestrator | qwen3-coder:free | Message routing, agent invocation |
| Router | nemotron-nano-9b | Task classification |
| Coder | qwen3-coder:free | Code generation |
| Reviewer | nemotron-3-super-120b | Code review |

## Roles from Research Repos
| Repo | Roles Found |
|------|-------------|
| AndyMik90/Auto-Claude | Auto-claude, task executor |
| smtg-ai/Claude-Squad | Squad members, task workers |
| parruda/Claude-Swarm | Swarm orchestrator, swarm workers |
| SuperClaude-Org/SuperClaude_Framework | Framework roles |
| revfactory/harness | Harness roles |

## Patterns Discovered
1. **Orchestrator-Worker Pattern**: 1 router + N workers (NanoClaw, Antigravity, Claude-Swarm)
2. **Specialist Pattern**: Different agents for different tasks (code, review, research)
3. **Container Isolation Pattern**: Each agent in isolated container (NanoClaw)
4. **Channel Pattern**: Different communication channels self-register (NanoClaw)
5. **Memory-per-Group Pattern**: Each group has isolated memory (NanoClaw)
6. **Free-First Model Pattern**: Free models primary, paid as fallback (NanoClaw, Antigravity)
7. **Local Fallback Pattern**: Ollama local models when cloud unavailable (NanoClaw)
