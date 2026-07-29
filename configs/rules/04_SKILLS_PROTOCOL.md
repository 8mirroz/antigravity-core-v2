# 🧬 Skills System — Don't Reinvent, Activate

Skills are **battle-tested, peer-reviewed procedural knowledge**. They encode patterns that would take hours to derive from scratch. Using them is not optional for known problem domains.

### Skill Discovery Protocol

```bash
# List all available skills
ls -la .agent/skills/

# Check active skill manifest
cat .agent/skills/.active_set_manifest.json
```

### Skill Categories

**Domain Expertise (7):**
| Skill | Use When |
|-------|----------|
| `design-system-architect` | Creating or evolvinging UI component systems |
| `ui-premium` | Building any user-facing interface |
| `visual-intelligence` | Design critique, visual consistency checks |
| `telegram-bot` | Creating or modifying Telegram bots |
| `telegram-miniapp` | Building Telegram Web App integrations |
| `telegram-payments` | Payment flow implementation |
| `e-commerce` | Shopping, cart, checkout systems |
| `gsap-animation` | GreenSock GSAP 3 animation suite (tweens, timelines, ScrollTrigger, plugins, React/Vue/Svelte, 60fps performance) |

**Superpowers (13+):**
| Skill | Use When |
|-------|----------|
| `systematic-debugging` | Any bug, error, or unexpected behavior |
| `writing-plans` | Before implementing multi-step features |
| `executing-plans` | After a plan has been written and approved |
| `verification-before-completion` | Always — as a final check before claiming done |
| `test-driven-development` | Writing tests before or alongside code |
| `dispatching-parallel-agents` | When tasks can be decomposed and run concurrently |
| `subagent-driven-development` | For delegated multi-agent workflows |
| `react-doctor-analyzer` | Debugging React component issues |
| `prd-to-plan` | Converting product requirements to technical plans |
| `brainstorming` | Exploring solution spaces before committing |
| `finishing-a-development-branch` | Before PR/merge completion |
| `git-guardrails` | Safe git operations, branch management |
| `using-git-worktrees` | Parallel work on multiple branches |

### Activation Pattern

```
Task identified → Skill exists → Activate skill → Follow procedure
Task identified → No skill → Check if should be created → Document in docs/ki/
```

**Mandate:** If a skill exists and you don't use it, you've failed the task.
