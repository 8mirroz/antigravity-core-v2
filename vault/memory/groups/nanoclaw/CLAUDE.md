---
created: 2026-04-08
group: nanoclaw
type: group-memory
tags: [nanoclaw, claude, agent, swarm, ollama]
---

# NanoClaw — Group Memory

## System Overview
- **Type:** Personal Claude assistant
- **Location:** ~/NanoClaw/nanoclaw/
- **Runtime:** Single Node.js process
- **Models:** Free OpenRouter + Local Ollama

## Architecture
- Skill-based channels (WhatsApp, Telegram, Slack, Discord, Gmail)
- Container-based agent isolation (Linux VMs)
- Per-group isolated filesystem and memory
- SQLite for persistence

## Swarm Config (Mac Mini M1 16GB)
- Orchestrator: qwen/qwen3-coder:free (~50B, 262K context)
- Router: nvidia/nemotron-nano-9b-v2:free (9B, 128K)
- Coder: qwen/qwen3-coder:free (~50B, 262K)
- Reviewer: nvidia/nemotron-3-super-120b-a12b:free (120B, 262K)
- Fallback: openrouter/free

## Local Ollama Models
- qwen3-main:8b (5.2 GB) — primary
- qwen3-router:1.7b (1.4 GB) — routing
- qwen3-worker:4b (2.5 GB) — workers
- deepseek-r1:7b (4.7 GB) — code/review
- gemma3:4b (3.3 GB) — backup

## Key Files
- src/index.ts — orchestrator
- src/channels/registry.ts — channel self-registration
- src/container-runner.ts — agent container spawning
- groups/{name}/CLAUDE.md — per-group memory

## Transferable Patterns
1. Free model tier routing → apply to Antigravity Core
2. Channel self-registration → adapt for Hermes skills
3. Group-based memory → already implemented
4. Ollama local fallback → use when API unavailable
