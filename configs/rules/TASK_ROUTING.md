# Task Routing Reference

> **Source of Truth:** `configs/orchestrator/router.yaml`
>
> This file is a **human-readable reference** only. At runtime, the orchestration system reads from `configs/orchestrator/router.yaml`.
> In case of any conflict, the YAML configuration takes precedence.

---

## 1. Classification Engine

### Step 1: Identify Task Type
| Type | ID | Keywords |
|---|---|---|
| **CONFIG** | T1 | .env, dependencies, config files, package.json |
| **FIX** | T2 | bug, error, lint, style, typography, visual bug |
| **IMPLEMENT** | T3 | feature, api, component, function, screen |
| **ARCHITECT** | T4 | new project, refactoring, migration, system design |
| **RESEARCH** | T5 | analyze, compare, choose stack, investigate |
| **DESIGN** | T6 | ui, ux, animation, theme, color, layout |
| **ASSET_GEN** | T8 | icon, logo, banner, photopea, graphics, asset |
| **TELEGRAM** | T7 | bot, mini app, payments, ton, stars, webapp |

### Step 2: Assess Complexity
| Level | ID | Criteria |
|---|---|---|
| **Trivial** | C1 | 1 file, <50 lines, no deps, no logic change |
| **Simple** | C2 | 1-3 files, single module, local logic only |
| **Medium** | C3 | 3-10 files, tests required, integration touchpoints |
| **Complex** | C4 | Cross-domain, architecture + data + UI, API changes |
| **Critical** | C5 | Security, production infra, payments, high uncertainty |

---

## 2. Execution Paths (Reference)

| Resource | C1 Trivial | C2 Simple | C3 Medium | C4 Complex | C5 Critical |
|---|---|---|---|---|---|
| **Path** | Fast Path (⚡) | Fast Path (⚡) | Quality Path (🔧) | Swarm Path (🐝) | Swarm Path (🐝) |
| **Agents** | 1 | 1 | 2 | 3 | 3 |
| **Max Tools** | 8 | 12 | 20 | 30 | 50 |
| **Human Audit** | No | No | No | Yes | Yes |

> For authoritative routing configuration, see `configs/orchestrator/router.yaml`.

---

## 3. Skill Mapping (Type → Skills)

| Type | Best Skills | Superpowers (Optional) |
|---|---|---|
| **CONFIG** | — | `writing-plans` |
| **FIX** | `systematic-debugging` | `test-driven-development`, `verification-before-completion`, `react-doctor-analyzer` |
| **IMPLEMENT** | — | `executing-plans`, `writing-plans`, `verification-before-completion`, `react-doctor-analyzer` |
| **ARCHITECT** | — | `writing-plans`, `dispatching-parallel-agents`, `subagent-driven-development` |
| **RESEARCH** | — | `brainstorming` |
| **DESIGN** | `ui-premium`, `design-system-architect`, `visual-intelligence` | `verification-before-completion`, `photopea-automation` |
| **ASSET_GEN** | `photopea-automation` | `visual-intelligence`, `generate-image` |
| **TELEGRAM** | `telegram-bot`, `telegram-miniapp` | `telegram-payments`, `e-commerce`, `verification-before-completion` |

### Cross-Cutting Optional External Skills (HF / ML)

For Hugging Face / ML workflow tasks, use the optional external pack from
`configs/skills/packs/huggingface-skills-pack.md`.

Trigger hints (examples): Hugging Face Hub, `hf` CLI, Hub datasets, model card eval tables,
HF Jobs, TRL fine-tuning, Trackio experiment tracking, paper publishing on Hub.

These skills are **not** in the default active set and require temporary activation in
`configs/skills/ACTIVE_SKILLS.md` before running the publish-skills command.

| Task Signal | Optional External Skills (Requires Activation) |
|---|---|
| Hub CLI / repo operations | `hugging-face-cli`, `hugging-face-tool-builder` |
| Datasets on Hub | `hugging-face-datasets` |
| Model card evals / benchmarks | `hugging-face-evaluation` |
| Cloud compute / batch jobs on HF | `hugging-face-jobs` |
| TRL / fine-tuning on HF Jobs | `hugging-face-model-trainer` |
| Papers on Hugging Face Hub | `hugging-face-paper-publisher` |
| Experiment metrics / dashboards | `hugging-face-trackio` |

### Cross-Cutting Optional External Resources (Awesome Claude Code)

For Claude Code configuration/meta-workflow tasks, use the optional external pack from
`configs/skills/packs/awesome-claude-code-pack.md`.

Trigger hints (examples): `claude` CLI setup, slash-command patterns, CLAUDE.md structure,
hook strategy, Claude-centric review/PR automation.

These resources are **not** in the default active set and are used as reference snippets/templates.

| Task Signal | Optional External Resources |
|---|---|
| Need reliable CLAUDE.md structure | `resources/claude.md-files/*/CLAUDE.md` |
| Need slash-command patterns | `resources/slash-commands/*/*.md` |
| Need workflow snippets (design review, docs flow) | `resources/workflows-knowledge-guides/*` |
| Need official Claude GitHub Actions examples | `resources/official-documentation/Claude-Code-GitHub-Actions/*.yml` |
| Need broad ecosystem lookup by category/license/activity | `THE_RESOURCES_TABLE.csv` |

---

## 4. Execution Workflow

1. **Evaluate**: Determine T-Type and C-Level.
2. **Select**: Pick the matrix column from Section 2.
3. **Load**: Read corresponding rules and skill files.
4. **Execute**: Follow the constraints of the selected level.

---

## 5. Escalation & Auto-Learning (Adaptive Swarm)

**Escalation Rules:**
- **Fast Path (FREE)** ➔ Fails 2x? Auto-escalate to **Quality Path (C3)**.
- **Quality Path (C3)** ➔ Fails 2x? Auto-escalate to **Swarm Path (C4)**.
- **Swarm Path (C4-C5)** ➔ Fails Review 2x? Escalate to human.

**Learning Loop (docs/ki/):**
- Post C3-C5 success, the orchestrator logs a brief retrospective.
- Reusable patterns are stored in `docs/patterns/` for FREE agents to use next time.
- Memory MCP server tracks cross-project agent performance metrics.
