---
created: 2026-04-08
group: antigravity-core
type: group-memory
tags: [antigravity, core, platform, multi-agent]
---

# Antigravity Core — Group Memory

## System Overview
- **Type:** Multi-agent platform with 5-tier routing (C1-C5)
- **Location:** ~/antigravity-core-v5-refactor/
- **CLI Tools:** qwen, opencode, cline, hermes (Zera)
- **Model:** qwen/qwen3-235b-a22b via OpenRouter

## Key Architecture
- **Router:** configs/orchestrator/router.yaml — C1-C5 tiers
- **Models:** configs/orchestrator/models.yaml — aliases + fallbacks
- **Roles:** 7 YAML contracts (architect, council, design_lead, engineer, orchestrator, reviewer, routine_worker)
- **MCP:** 12 profiles mapping task types to server sets
- **Skills:** 35+ skills (8 domain + 21 superpowers + 6 Zera)
- **Workflows:** 42 workflow files (.agent/workflows/)
- **Memory:** BM25 + Obsidian hybrid

## Active Projects
- Claw-code integration (5 council proposals)
- Hermes Agent + Zera integration
- Obsidian vault knowledge management
- Self-evolution pipeline

## Patterns & Lessons
- API keys need validation before use (old key was invalid)
- Install first, configure after (Artem prefers seeing it working)
- Copy configs from existing rather than create from scratch
- SSL issues on macOS — use GIT_SSL_NO_VERIFY=true

## Decisions
- Zera uses qwen/qwen3-235b-a22b model
- Vault at ~/antigravity-vault/ with structured memory
- 7 autonomous cron jobs for Zera
- 6 swarm patterns discovered from NanoClaw
