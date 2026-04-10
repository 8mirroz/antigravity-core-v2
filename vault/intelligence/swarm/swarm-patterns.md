---
created: 2026-04-08
source: multi-agent-scan
type: swarm-patterns
tags: [swarm, orchestration, patterns]

# Swarm Orchestration Patterns

## Pattern 1: Model Tier Routing
Used by: NanoClaw, Antigravity Core
```
Fast/Cheap models → Classification, routing, extraction
Balanced models → Planning, synthesis, implementation
Premium models → Review, audit, strategy
```

## Pattern 2: Container Isolation
Used by: NanoClaw
- Each agent in isolated Linux VM container
- Per-group filesystem isolation
- Per-group memory isolation (SQLite)
- IPC via file system watcher

## Pattern 3: Channel Self-Registration
Used by: NanoClaw
- Channels (WhatsApp, Telegram, Slack, Discord, Gmail) register at startup
- Skills per channel
- Auto-discovery of capabilities

## Pattern 4: Free-First with Local Fallback
Used by: NanoClaw, Antigravity Core
```
1. FREE Cloud (OpenRouter) — primary
2. Local Ollama (Metal GPU) — offline fallback
3. Paid Cloud — backup when free quota exceeded
```

## Pattern 5: Group-Based Memory
Used by: NanoClaw
- `groups/{name}/CLAUDE.md` — per-group memory
- Isolated context per communication channel
- No cross-group memory leakage

## Pattern 6: Scheduled Task System
Used by: NanoClaw, Antigravity Core
- Cron-based task scheduling
- Task queue with priority
- Retry with backoff

## Integration Opportunities for Zera
1. Use NanoClaw's free model tier routing in Antigravity Core
2. Adopt container isolation for sensitive tasks
3. Add channel self-registration pattern to Hermes skills
4. Implement group-based memory for different project contexts
5. Use Ollama local fallback for Hermes when API unavailable
