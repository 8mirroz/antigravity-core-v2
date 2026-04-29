# QWEN Agent Efficiency Card

**Version:** 1.0 | **Status:** Active | **Updated:** 2026-02-22

---

## Quick Stats

| Metric | Value |
|--------|-------|
| **Active Skills** | 18 (7 domain + 11 superpowers) |
| **Model Tier** | Free-first (4 models available) |
| **Ralph Loop** | Enabled (3-7 iter, score ≥0.70) |
| **Integration** | Full `/neo` workflow support |

---

## Performance Profile

### Speed by Path
| Path | Complexity | Avg Time | Success Rate |
|------|------------|----------|--------------|
| **Fast** | C1-C2 | 30-60s | 95%+ |
| **Quality** | C3 | 2-4 min | 85-90% |
| **Swarm** | C4-C5 | 5-10 min | 75-85% |

### Ralph Loop Scores (Projected)
| Metric | Weight | Expected |
|--------|--------|----------|
| Correctness | 0.35 | 0.75-0.85 |
| Speed | 0.20 | 0.80-0.90 |
| Code Quality | 0.20 | 0.70-0.80 |
| Token Efficiency | 0.15 | 0.65-0.75 |
| Tool Success | 0.10 | 0.85-0.95 |
| **Weighted Total** | 1.00 | **0.76-0.84** ✅ |

---

## Optimal Usage

### When to Use QWEN
- ✅ **C1-C2 tasks** → Fast Path (QWEN-7B)
- ✅ **C3 code generation** → Quality Path (QWEN-Coder-32B)
- ✅ **Design System tasks** → `design-system-architect` skill
- ✅ **Telegram bots** → `telegram-bot/miniapp` skills
- ✅ **Debugging** → `systematic-debugging` skill

### When to Escalate
- ⚠️ **C4-C5 architecture** → `/neo` + DeepSeek-R1 judge
- ⚠️ **Security-critical** → Reasoning tier required
- ⚠️ **Ralph Loop fails 2x** → Escalate to human

---

## Configuration Files

| File | Purpose |
|------|---------|
| `QWEN.md` | Context file (workspace root) |
| `configs/tooling/qwen_context_agent.json` | Agent registration |
| `.agent/config/model_router.yaml` | Router config (v3.1) |
| `configs/tooling/mcp_profiles.json` | MCP integration |
| `configs/tooling/model_providers.json` | Model aliases |
| `configs/tooling/model_routing.json` | Routing rules |

---

## Commands

```bash
# Health check
python3 repos/packages/agent-os/scripts/swarmctl.py doctor

# Triage task
python3 repos/packages/agent-os/scripts/swarmctl.py triage "fix button style"

# Route with /neo
python3 repos/packages/agent-os/scripts/swarmctl.py route "new feature" --task-type T3 --complexity C3

# Publish skills
python3 repos/packages/agent-os/scripts/swarmctl.py publish-skills
```

---

## Definition of Done Checklist

Before marking task complete:
- [ ] README.md exists (purpose, install, run)
- [ ] `.env.example` exists (if env vars used)
- [ ] Code passes lint/format
- [ ] Error handling implemented
- [ ] Happy-path test exists
- [ ] Docs updated (`docs/ki/` or `docs/adr/`)

---

## Model Aliases

```json
{
  "qwen-7b-free": "qwen/qwen-2.5-7b-instruct:free",
  "qwen-coder-free": "qwen/qwen-2.5-coder-32b-instruct:free"
}
```

---

## Active Skills

**Domain (7):**
- `design-system-architect`
- `ui-premium`
- `visual-intelligence`
- `telegram-bot`
- `telegram-miniapp`
- `telegram-payments`
- `e-commerce`

**Superpowers (11):**
- `systematic-debugging`
- `writing-plans`
- `executing-plans`
- `verification-before-completion`
- `dispatching-parallel-agents`
- `subagent-driven-development`
- `requesting-code-review`
- `receiving-code-review`
- `test-driven-development`
- `using-git-worktrees`
- `finishing-a-development-branch`

---

## Trace Events

```json
{
  "qwen_agent_initialized": "ISO8601",
  "qwen_triage_completed": {"task_type": "T*", "complexity": "C*"},
  "qwen_ralph_iteration": {"iteration": 1, "score": 0.75},
  "qwen_task_completed": {"outcome": "success|failure|escalated"}
}
```

---

## Documentation

- **Full Report:** `docs/ki/QWEN_NEO_INTEGRATION_EFFICIENCY_2026-02-22.md`
- **Workspace Standard:** `configs/rules/WORKSPACE_STANDARD.md`
- **Agent Rules:** `configs/rules/AGENT_ONLY.md`
- **Task Routing:** `configs/rules/TASK_ROUTING.md`
- **Ralph Loop:** `.agent/workflows/ralph-loop.md`
- **Neo Workflow:** `.agent/workflows/multi-agent-routing-v3-free-first.md`

---

## Contact & Support

For issues or questions:
1. Check `docs/ki/` for existing patterns
2. Run `swarmctl.py doctor` for system health
3. Review `.agent/memory/memory.jsonl` for session history
