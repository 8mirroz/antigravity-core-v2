---
created: 2026-04-08
type: integration-priority-matrix
source: zera-self-evolution
tags: [integration, priorities, action-items]

# Integration Priority Matrix — NanoClaw → Zera → Antigravity Core

## P0 — Implement Now (high impact, low effort)

### 1. Free Model Tier Routing
**Source:** NanoClaw SWARM_CONFIG_SUMMARY.md
**What:** Add NanoClaw free model routing to Antigravity Core
- Orchestrator: qwen/qwen3-coder:free
- Router: nvidia/nemotron-nano-9b-v2:free
- Coder: qwen/qwen3-coder:free
- Reviewer: nvidia/nemotron-3-super-120b-a12b:free
- Fallback: openrouter/free

**Impact:** $0 cost for most tasks, same quality
**Effort:** 30 min

### 2. Group-Based Memory in Vault
**Source:** NanoClaw groups/{name}/CLAUDE.md
**What:** Per-project memory sections:
- ~/antigravity-vault/memory/groups/antigravity-core/
- ~/antigravity-vault/memory/groups/rivo/
- ~/antigravity-vault/memory/groups/electromax/
- ~/antigravity-vault/memory/groups/axel/

**Impact:** Isolated context per project, no confusion
**Effort:** 15 min

### 3. Ollama Local Fallback
**Source:** NanoClaw OLLAMA_ORCHESTRATOR.md
**What:** When OpenRouter API fails, fallback to local Ollama models
- qwen3-main:8b (5.2 GB) — primary orchestrator
- qwen3-router:1.7b (1.4 GB) — task routing
- qwen3-worker:4b (2.5 GB) — worker tasks
- deepseek-r1:7b (4.7 GB) — code/review
- gemma3:4b (3.3 GB) — backup

**Impact:** Works offline, no API dependency
**Effort:** 1 hour (install Ollama + models)

## P1 — Implement This Week (high impact, medium effort)

### 4. Channel Self-Registration for Hermes Skills
**Source:** NanoClaw src/channels/registry.ts
**What:** Hermes skills auto-register capabilities at startup
**Impact:** Dynamic skill discovery, no manual config
**Effort:** 2-3 hours

### 5. Container Isolation for Sensitive Tasks
**Source:** NanoClaw src/container-runner.ts
**What:** Run sensitive tasks in isolated containers
**Impact:** Security, reproducibility
**Effort:** 3-4 hours

### 6. Unified Role Mapping
**Source:** intelligence/roles/unified-role-registry.md
**What:** Map NanoClaw roles to Antigravity Core roles to Zera modes
**Impact:** Cross-system role coordination
**Effort:** 1 hour

## P2 — Implement This Month (medium impact, high effort)

### 7. Auto-Discover from Research Repos
**Source:** 20 repos in CodexA research
**What:** Monitor repos for new patterns, auto-test, auto-integrate
**Impact:** Continuous improvement from ecosystem
**Effort:** 4-6 hours

### 8. Swarm Pattern Application
**Source:** intelligence/swarm/swarm-patterns.md
**What:** Apply all 6 swarm patterns to Antigravity Core
**Impact:** Full swarm optimization
**Effort:** 1-2 days
