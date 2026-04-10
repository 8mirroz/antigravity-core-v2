# AI_AGENT_BRIEF_MULTI_MODEL_STACK_RESEARCH_2026-02-22

## Назначение
Инструкция для другого AI-агента: провести сравнительный анализ и подготовить решение по развитию Antigravity-подобной мультиагентной системы разработки (multi-model, multi-workflow, skill-driven) с акцентом на скорость, логичность разработки, управляемость и безопасность.

Дата среза: `2026-02-22`.

## Режим работы (обязательный)
- Read-only анализ источников и конфигов по умолчанию.
- Любые изменения описывать как `diff-spec`, без прямого применения.
- Секреты/ключи не выводить, маскировать как `***REDACTED***`.
- Выводить финальный отчет на русском языке.
- Английские названия инструментов, моделей, файлов, конфигов и API — сохранять в оригинале.

## Цель для агента
Подготовить decision-ready отчет для владельца Antigravity-системы:
- варианты архитектурного развития (сценарии/билды)
- логика выбора между сценариями
- баллы оптимизации и улучшения
- срез актуальных популярных билдов/инструментов в экосистеме agentic coding
- практические лайфхаки/паттерны внедрения
- backlog `diff-spec` изменений для Antigravity

## Что считать “билдом” в этом отчете
Под "build" понимается один из следующих типов:
1. Готовая agentic IDE/CLI платформа (`Cline`, `Roo Code`, `OpenHands`, `Aider`, `Gemini CLI`, `Continue`).
2. Антигравити-ориентированный skill/workflow stack (`antigravity-awesome-skills`, `antigravity-skills`, `Antigravity-Workflow-System`).
3. Оркестрационная сборка/набор практик (например, `GitHub Agentic Workflows` + локальные CLI-агенты + Antigravity skills).
4. Community build / setup guide / automation wrapper (например, `ccmanager`, `sparcaroo`, `CRCT`, локальные LLM setups).

## Обязательный формат результата от агента
1. Executive Summary (RU)
2. Варианты решения (3-5 сценариев)
3. Логика выбора (decision tree + scoring)
4. Баллы оптимизации и улучшения для Antigravity
5. Исследование экосистемы билдов (актуальные и популярные)
6. Свежие источники (GitHub / Reddit / News / Blogs / Community builds)
7. Рекомендованный roadmap 30/60/90 дней
8. `diff-spec` backlog (без применения)

## Scoring-логика (обязательная)
Используй взвешенную оценку `0-100`.

### A. Build Fit Score (для внешних инструментов/билдов)
Формула:
`BuildFit = 0.20*Speed + 0.20*ReasoningQuality + 0.15*MultiModelFlex + 0.15*ControlSafety + 0.10*Extensibility + 0.10*CostEfficiency + 0.10*OperationalSimplicity`

Оценка шкал (`0-10`):
- `Speed`: скорость выполнения типовых задач / latency / time-to-first-change
- `ReasoningQuality`: качество планирования и структурных решений
- `MultiModelFlex`: поддержка нескольких моделей/провайдеров/роутинга
- `ControlSafety`: sandbox, approvals, auditability, permission model
- `Extensibility`: MCP/plugins/custom tools/skills/workflows
- `CostEfficiency`: стоимость и возможность free-first/budget routing
- `OperationalSimplicity`: сложность внедрения/поддержки/обновлений

### B. Antigravity Improvement Score (для внутренних улучшений)
Формула:
`ImprovementScore = 0.35*Impact + 0.20*RiskReduction + 0.15*SpeedGain + 0.15*MaintainabilityGain + 0.15*Feasibility`

Шкалы (`0-10`):
- `Impact`: вклад в качество/скорость/масштабируемость
- `RiskReduction`: снижение security/process drift/operational risk
- `SpeedGain`: ускорение разработки/аудита/внедрения
- `MaintainabilityGain`: улучшение управляемости и воспроизводимости
- `Feasibility`: реалистичность внедрения с учетом текущей системы

## Правила выбора (decision logic)
Агент должен выбрать 1 основной и 1 резервный сценарий по следующей логике:

### Если приоритет = скорость поставки + низкий бюджет
- выбирать `free-first hybrid` build
- опора на `Gemini CLI` / `Cline` / `Roo Code` / `OpenRouter free models`
- обязательны: строгие workflow guardrails, checkpoints, trace/logging

### Если приоритет = качество архитектуры и логичность изменений
- выбирать `quality-first` build
- разделять роли: planner / coder / reviewer
- обязательны: atomic plans, review gate, regression checks

### Если приоритет = корпоративная управляемость и CI automation
- выбирать `GitHub Agentic Workflows` + локальные агенты для dev-loop
- обязательны: read-only-by-default, safe outputs, approvals, audit trails

### Если приоритет = open-source control / self-hosting
- выбирать `OpenHands` или комбинацию `Aider + skills/workflows + local infra`
- обязательны: sandboxing, secret hygiene, reproducible environments

## Варианты решения (шаблон для заполнения агентом)
Для каждого варианта агент обязан заполнить:
- `Name`
- `When to choose`
- `Core stack`
- `Routing model`
- `Strengths`
- `Weaknesses`
- `Risks`
- `Build Fit Score (0-100)`
- `Expected improvement for Antigravity (0-100)`

Минимум 4 варианта:
1. `Antigravity Free-First Local Builder`
2. `Antigravity Quality-First Architect Build`
3. `Antigravity + GitHub Continuous AI Build`
4. `Open-Source Self-Hosted Agent Lab Build`

## Исследование экосистемы: что анализировать обязательно
### Core Coding Agents / IDE/CLI Builds
- `google-gemini/gemini-cli`
- `cline/cline`
- `RooCodeInc/Roo-Code`
- `OpenHands/OpenHands`
- `Aider-AI/aider`
- `continuedev/continue`

### Antigravity-related Stacks
- `sickn33/antigravity-awesome-skills`
- `rmyndharis/antigravity-skills`
- `Haaaiawd/Antigravity-Workflow-System`

### Orchestration / Continuous Agentic Ops
- `GitHub Agentic Workflows (gh-aw)`
- community wrappers / session managers / MCP setups (examples below)

## Практические лайфхаки и паттерны (агент должен включить в отчет)
Ниже список тем, которые агент обязан покрыть как operational hacks:
- `Plan -> Execute -> Review` с разными моделями вместо "один агент делает всё"
- `read-only default` + явные write gates
- `checkpointing` / `restore` для безопасной итерации
- `skills as procedural memory`, `workflows as execution memory`
- `trace file` + пост-задачный retro capture в `docs/ki/`
- `free-first routing` c budget caps и forced escalation на C3/C4
- `MCP profile minimization` (минимальный набор серверов под задачу)
- `context discipline` (scoped search, depth limits, no root grep on huge repos)
- `tool latency budgeting` и выделение bottleneck (model vs tool vs repo indexing)

## Актуальный research snapshot (на 2026-02-22)
Ниже стартовый срез, который агент должен использовать и уточнять внутри итогового отчета.

### A. Popular / current coding-agent builds (GitHub snapshot)
1. `google-gemini/gemini-cli`
- ~`95.3k` stars, `11.5k` forks, latest release `v0.29.5` (Feb 19, 2026).
- Strong points: free tier, weekly stable/preview cadence + nightly, MCP support, GitHub integration, large context positioning.
- Relevance to Antigravity: strong free-first candidate for orchestrator/researcher lanes.

2. `OpenHands/OpenHands`
- ~`68.1k` stars, `8.5k` forks, release `1.4.0` (Latest Feb 18, 2026).
- Strong points: SDK + CLI + GUI + cloud, multi-interface agent platform, good for self-hosted experimentation.
- Relevance: viable lab for open-source agent-runtime comparisons.

3. `cline/cline`
- ~`58.2k` stars, `5.8k` forks, release `v3.66.0` (Latest Feb 19, 2026).
- Strong points: human-in-the-loop approvals, browser + terminal + MCP, checkpoints, cost tracking.
- Relevance: closest fit to guarded interactive coding loops and MCP-heavy workflows.

4. `Aider-AI/aider`
- ~`40.8k` stars, `3.9k` forks (release visible in snapshot: `v0.86.0` dated Aug 9, 2025 on GitHub page snapshot).
- Strong points: terminal-first precision edits, codebase map, git-native workflow, low-friction pairing.
- Relevance: strong coder lane / low-cost deterministic implementation lane.

5. `continuedev/continue`
- ~`31.5k` stars, `4.2k` forks, release `v1.2.16-vscode` (Latest Feb 17, 2026).
- Strong points: CLI/TUI/headless/cloud agents, CI-oriented positioning, source-controlled checks.
- Relevance: useful for background agents and policy-controlled automation.

6. `RooCodeInc/Roo-Code`
- ~`22.3k` stars, `3k` forks (redirected from `RooVetGit`), multi-mode dev-team-in-editor positioning.
- Strong points: `Code/Architect/Ask/Debug/Custom Modes`, MCP servers, strong UX for mode-based work.
- Relevance: excellent pattern source for mode separation inside Antigravity workflows.

### B. Antigravity-related ecosystem snapshot
1. `sickn33/antigravity-awesome-skills`
- ~`13.9k` stars, `2.6k` forks, repo README shows `887+` skills and `V5.10.0 Workflows Edition` messaging.
- Notable trend: workflows became first-class (bundles vs workflows split), strong multi-tool compatibility matrix (Claude/Gemini/Codex/Antigravity/Cursor/OpenCode).
- Relevance: richest procedural skill layer and workflow catalog benchmark for Antigravity.

2. `rmyndharis/antigravity-skills`
- ~`387` stars, `74` forks.
- Relevance: curated complementary skills and template patterns, especially for Antigravity-specific skill porting.

3. `Haaaiawd/Antigravity-Workflow-System`
- ~`74` stars, `9` forks, no releases published.
- Positioning: plan+skills structure to reduce architecture drift in agentic workflows.
- Relevance: directly aligned with Antigravity's need for architect-first orchestration.

### C. Continuous AI / multi-model orchestration trend signal
1. `GitHub Agentic Workflows` (technical preview, GitHub Blog Feb 13, 2026)
- Markdown-authored workflows with guardrails, safe outputs, read-only-by-default execution in Actions.
- Supports using different coding agent engines in GitHub Actions (Copilot/Claude/Codex by configuration).
- Relevance: сильный референс для безопасного CI-уровня агентного исполнения и policy-first automation.

2. `Anthropic Claude blog` (Jan-Feb 2026 posts)
- Signals around Claude Code desktop automation, contribution metrics, and skills-building guidance.
- Relevance: подтверждает смещение рынка в сторону measurable agent productivity + reusable skills/procedural memory.

## Свежие новости / источники для исследования (обязательно приложить в итоговом отчете)
Агент должен выдать минимум 15 ссылок и разнести их по типам: `GitHub`, `Reddit`, `Official blogs/news`, `Community builds`.

### Priority GitHub Sources
- `https://github.com/google-gemini/gemini-cli`
- `https://github.com/cline/cline`
- `https://github.com/OpenHands/OpenHands`
- `https://github.com/Aider-AI/aider`
- `https://github.com/continuedev/continue`
- `https://github.com/RooCodeInc/Roo-Code`
- `https://github.com/sickn33/antigravity-awesome-skills`
- `https://github.com/rmyndharis/antigravity-skills`
- `https://github.com/Haaaiawd/Antigravity-Workflow-System`
- `https://github.github.io/gh-aw/`

### Priority Reddit Sources (anecdotal sentiment, not hard truth)
- `https://www.reddit.com/r/ChatGPTCoding/comments/1li02wh/best_cli_ai_coding_tool/`
- `https://www.reddit.com/r/cursor/comments/1j21lo8/cursor_vs_claude_code/`
- Дополнительно найти свежие треды по `r/cline`, `r/RooCode`, `r/ChatGPTCoding`, `r/vibecoding` (последние 3-6 месяцев)

### Priority Official / News Sources
- `https://github.blog/ai-and-ml/automate-repository-tasks-with-github-agentic-workflows/`
- `https://claude.com/blog`
- `https://www.anthropic.com/events/code-with-claude-2025`
- (Опционально) официальные changelog/blog-страницы инструментов, если доступны

### Community builds / bloggers / hacks (examples to inspect)
- `https://github.com/kbwo/ccmanager` (session manager wrapper for multiple coding CLIs)
- `https://github.com/jodobear/sparcaroo` (Roo Code + MCP setup)
- `https://github.com/RPG-fan/Cline-Recursive-Chain-of-Thought-System-CRCT-` (Cline/Roo workflow system experiment)
- `https://gist.github.com/StevenSong/2f69e668e0a6aee920ccc9e50e95e10a` (Cline + local Ollama/Qwen setup)
- `https://github.com/automata/aicodeguide` (community roadmap / tool positioning)

## Инструкция по анализу источников (как думать)
### 1) Отделяй маркетинг от инженерных свойств
- Маркетинг: "10x productivity", "best", "ultimate"
- Инженерные свойства: approvals, rollback/checkpoints, releases cadence, MCP support, headless mode, CI integration, traceability, sandboxing

### 2) Отделяй сигнал от шума в Reddit
Reddit использовать только для:
- выявления повторяющихся pain points
- сравнений UX/cost/quality в реальной практике
- лайфхаков по setup и workflow
Не использовать Reddit как источник объективных benchmark-метрик.

### 3) Приоритизируй свойства, релевантные Antigravity
- skills/workflows compatibility
- multi-model routing potential
- policy/guardrail support
- observability / metrics
- CI + local dev loop cohesion

## Шаблон таблиц (агент обязан заполнить)

### Таблица 1. Сравнение билдов
| Build | Type | Multi-model | MCP/Extensions | Guardrails | Speed (0-10) | Logic (0-10) | Build Fit (0-100) | Best Use Case |
|---|---|---|---|---|---:|---:|---:|---|

### Таблица 2. Варианты внедрения для Antigravity
| Variant | Core Stack | Why Choose | Risks | Build Fit | Antigravity Improvement | Decision |
|---|---|---|---|---:|---:|---|

### Таблица 3. Баллы оптимизации (Antigravity internal)
| Improvement | Impact | Risk Reduction | Speed Gain | Maintainability | Feasibility | Improvement Score | Priority |
|---|---:|---:|---:|---:|---:|---:|---|

## Минимальный список улучшений, которые агент обязан оценить (Antigravity)
- Unified routing precedence (`model_routing.json` vs `.agent/config/model_router.yaml`)
- `skill_drift_validator`
- `mcp_profile_consistency_checker`
- `AGENT_OS_TRACE_FILE` schema + collector
- Retro/KI capture template generator
- Security hardening for local configs (env-only secret references)
- Workflow/rules contradiction checks (lint for `.agent/workflows/*.md` vs `configs/rules/*`)
- Benchmark harness for free-tier models (triage/conflict/design/review tasks)

## Логика выбора финального варианта (обязательная)
В конце отчета агент должен выбрать:
- `Primary recommendation`
- `Fallback recommendation`
- `What to test next (2-week experiment)`

Правило выбора:
- Если `Build Fit >= 75` и `Antigravity Improvement >= 70` и `операционный риск приемлем` -> кандидат на `Primary`
- Если `Build Fit >= 65` и `стоимость/сложность ниже primary` -> кандидат на `Fallback`
- Если `Build Fit < 65`, но `экспериментальная ценность высокая` -> отправить в `Lab / sandbox` сценарии

## Источники (фиксированный стартовый набор, уже подтвержденный на дату среза)
Ниже ссылки, которые уже можно использовать как baseline и обязательно процитировать в итоговом отчете:

### GitHub / Official repos
- `https://github.com/google-gemini/gemini-cli`
- `https://github.com/cline/cline`
- `https://github.com/OpenHands/OpenHands`
- `https://github.com/Aider-AI/aider`
- `https://github.com/continuedev/continue`
- `https://github.com/RooCodeInc/Roo-Code`
- `https://github.com/sickn33/antigravity-awesome-skills`
- `https://github.com/rmyndharis/antigravity-skills`
- `https://github.com/Haaaiawd/Antigravity-Workflow-System`

### GitHub/GitHub Next docs & blog
- `https://github.github.io/gh-aw/`
- `https://github.blog/ai-and-ml/automate-repository-tasks-with-github-agentic-workflows/`

### Anthropic / Claude blog & event pages
- `https://claude.com/blog`
- `https://www.anthropic.com/events/code-with-claude-2025`

### Reddit (community sentiment)
- `https://www.reddit.com/r/ChatGPTCoding/comments/1li02wh/best_cli_ai_coding_tool/`
- `https://www.reddit.com/r/cursor/comments/1j21lo8/cursor_vs_claude_code/`

## Требования к качеству итогового отчета
- Не менее `3` вариантов внедрения с прозрачной логикой выбора
- Не менее `10` оцененных улучшений Antigravity с баллами
- Не менее `15` внешних ссылок, включая GitHub + Reddit + official blog/news
- Все свежие данные сопровождать конкретной датой (например, `Feb 19, 2026`)
- Ясно отделять `facts` / `inference` / `anecdotal community sentiment`

## Примечание для агента
Если данные по звездам/релизам противоречат друг другу между агрегаторами и GitHub — доверять GitHub странице репозитория (или релизам GitHub) как основному источнику истины.
