---
created: 2026-04-08
source: /Users/user/projects/AXEL Dashboard/
type: project-config
tags: [project, agent-config, AXEL Dashboard]

# Project: AXEL Dashboard

## Agent Configs Found
- `/Users/user/projects/AXEL Dashboard/QWEN.md` (     226 lines)
- `/Users/user/projects/AXEL Dashboard/.claude/settings.local.json` (      14 lines)
- `/Users/user/projects/AXEL Dashboard/.agent` (? lines)
- `/Users/user/projects/AXEL Dashboard/.vscode/settings.json` (       2 lines)
- `/Users/user/projects/AXEL Dashboard/CLAUDE.md` (      75 lines)

## Key Files Content

### /Users/user/projects/AXEL Dashboard/CLAUDE.md
```
# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Commands

### Development
```bash
npm run dev          # Start dev server (port 3000)
npm run build        # Production build
npm run lint         # ESLint via next lint
npm run typecheck    # tsc --noEmit
```

### Testing
```bash
npm run test             # Vitest unit tests (single run)
npm run test:watch       # Vitest in watch mode
npm run test:e2e         # Full Playwright suite (Chromium, Firefox, WebKit, Pixel 5, iPhone 12)
npm run test:e2e:smoke   # Playwright smoke tests only (Chromium)
```

### CI Pipeline
```bash
npm run axel-ci      # Full 11-step sequential gate: lint → typecheck → unit tests → contracts → security → build → chaos → e2e smoke → bundle size → nightly → chromatic
# Set AXEL_SKIP_E2E=1 to skip e2e step
```

### Specialized Checks
```bash
npm run contracts:check  # Validates AxelTaskSpec/EggentTaskSpecV1 contracts
npm run security:audit   # Checks secret masking, CSP headers, scans logs for leaked credentials
npm run chaos:check      # Resilience checks
npm run bundle:check     # Enforces bundle size limits
npm run doctor           # Agent tooling health (python3 tools/agent-os/scripts/swarmctl.py doctor)
```

## Architecture

**Stack**: Next.js 15.1 (App Router) + React 19 + TypeScript 5.6 strict mode. Styling via Tailwind CSS 3.4, dark theme only (`bg-neutral-950`). State via Zustand 5.0. Animations via GSAP 3.12 (graph) + Framer Motion 11 (UI). Path alias `@/*` → `src/*`.

### Component Hierarchy (Atomic Design)
`src/components/` strictly follows atoms → molecules → organisms → templates. No cross-level composition skipping.

### Global State
Single `useDashboardStore` (Zustand) in `src/stores/` holds all runtime state: `models[]`, `executionNodes[]`, `systemHealth`, `lastHeartbeat`. Actions are co-located in the store.

### WebSocket Bridge
`src/lib/websocket/websocketBridge.ts` exports `useWebSocketBridge()` — manages a WebSocket ref, auto-reconnects (max 5 attempts), dispatches typed messages (`state_update`, `task_started`, `task_completed`, `task_failed`, `model_status`) into Zustand. Connects to `NEXT_PUBLIC_WS_URL` (default `ws://localhost:8080`).

### Task Specification Contracts
`src/lib/specs/taskSpecs.ts` defines two typed contracts:
- `AxelTaskSpec` — planning source of truth (phase, wave, lane, budget, acceptance criteria)
- `EggentTaskSpecV1` — runtime contract for agent swarm commands
- `mapAxelToEggent()` performs deterministic transformation between them. The `contracts:check` CI step validates these.

### Security
- `src/lib/security/secretMasking.ts` provides `maskSecrets()`, `maskObject()`, `safeStringify()`, `sanitizeInput()` — used across all logging paths to redact API keys, JWTs, session tokens, AWS credentials.
- `next.config.js` enforces strict CSP (`default-src 'self'`, `object-src 'none'`, `frame-ancestors 'none'`), `X-Content-Type-Options`, and `Referrer-Policy`.
- `scripts/security-audit.mjs` scans `logs/runtime/*.jsonl` for leaked credentials as a CI step.

### Performance
- `src/workers/dataTransform.worker.ts` offloads heavy transforms off the main thread (targeting INP < 200ms). Use via `useDataTransform` hook.
- `src/hooks/useGraphAnimation.ts` uses GSAP for execution graph animations — always kills stale animations before creating new ones.

### Autonomous Agent Tooling
- `./axel` shell script runs the swarm loop
- `tools/agent-os/scripts/swarmctl.py` is the Python orchestrator
- Git post-commit hook auto-triggers the agent loop

## Testing Notes

**Unit tests (Vitest)**: 70% coverage threshold enforced (lines/functions/branches/statements). Tests co-located alongside source in `src/**/*.{test,spec}.{ts,tsx}`.

**E2E tests (Playwright)**: Base URL `http://127.0.0.1:4173` (configurable via `AXEL_E2E_PORT`). Dev server starts automatically. Test files in `e2e/`: smoke, accessibility (WCAG AA/AAA), and responsive viewports.
```

### /Users/user/projects/AXEL Dashboard/QWEN.md
```
# AXEL Dashboard — Project Context

## Project Overview

**AXEL Dashboard** is a production-grade AI Web-Orchestrator UI that unifies multiple AI web interfaces (LLMs, tools, search) into a single orchestration layer. The system operates without direct API keys by leveraging web session management and model adapters.

### Core Purpose
- Provide a "Technical Authority + Deterministic Control" dashboard for multi-model AI orchestration
- Visualize live execution graphs of AI tasks in real-time
- Manage model identities through Model Cards with status, latency, and identity tokens
- Enable hybrid workflow automation via the `/axel` autonomous runner

### Key Technologies
| Layer | Technology |
|-------|------------|
| Framework | Next.js 15 (App Router) |
| Language | TypeScript 5.6 |
| Styling | Vanilla CSS (Design Tokens) + Tailwind CSS |
| Animation | Framer Motion (micro-interactions) + GSAP (graph traversal) |
| State | Zustand (high-frequency WebSocket updates) |
| Testing | Vitest (unit) + Playwright (e2e) + Chromatic (visual regression) |
| Build/CI | Docker (isolated gate) |

## Repository Structure

```
AXEL Dashboard/
├── AI_Web_Orchestrator_Production_Spec_2026/   # Technical specification documents
│   ├── ARCHITECTURE.md                         # High-level system architecture
│   ├── ORCHESTRATION_ENGINE.md                 # Execution flow & debate patterns
│   ├── MODEL_ADAPTER_LAYER.md                  # Playwright-based model adapters
│   ├── MEMORY_ENGINE.md                        # Persistent context & knowledge
│   ├── ROUTING_MATRIX.md                       # Weighted routing logic
│   ├── EXECUTION_GRAPH.md                      # Task execution visualization
│   ├── SECURITY_AND_STABILITY.md               # Security baseline & CSP
│   └── DEPLOYMENT_PLAN.md                      # Phased deployment strategy
├── genesis/                                     # Product requirements & WBS
│   └── v1/
│       ├── 01_PRD.md                           # Product requirements document
│       ├── 02_ARCHITECTURE_OVERVIEW.md         # Architecture boundary definition
│       ├── 05_TASKS.md                         # WBS dependency graph & tasks
│       └── 04_SYSTEM_DESIGN/
│           ├── ai-control-center-ui.md         # Atomic Design 2.0 component spec
│           └── _research/
├── stitch/                                      # UI implementation artifacts
│   ├── ai_orchestrator_dashboard_*/            # Main dashboard screens
│   ├── model_control_center_*/                 # Model identity management
│   ├── routing_matrix_config_*/                # Routing configuration UI
│   ├── task_studio_workspace_*/                # Task decomposition workspace
│   ├── performance_analytics_dashboard_*/      # Metrics & analytics
│   └── ... (other feature modules)
├── PLAN.md                                      # Autonomous workflow plan (axel)
└── QWEN.md                                      # This file
```

## Building and Running

### Prerequisites
- `python3` + `docker` (minimum infrastructure)
- Node.js 18+ (for Next.js development)

### Development Commands

```bash
# Main autonomous runner (full swarm loop)
./axel

# Quality gate (runs in Docker)
./axel-ci

# Tooling validation
python3 tools/agent-os/scripts/swarmctl.py eggent-validate --pack-root tools/eggent-pack

# Diagnostic check
python3 tools/agent-os/scripts/swarmctl.py doctor
```

### Implementation Waves

| Wave | Focus | Exit Criteria |
|------|-------|---------------|
| **Wave 1** | Foundation (tokens, typography, atoms, security baseline) | FD-01..FD-04 green |
| **Wave 2** | Core Layout + Core Operator Modules | LY-01..LY-03, AI-01..AI-02 green |
| **Wave 3** | Orchestration Visibility (WebSocket live) | AI-03, ST-01..ST-04 green |
| **Wave 4** | Operations & Governance (responsive, a11y) | QA-01..QA-02 green + Chromatic pass |
| **Wave 5** | Hardening (failure injection, SLA, security audit) | Full `./axel-ci` green + e2e smoke pass |

## Development Conventions

### Atomic Design 2.0

Components follow Atomic Design hierarchy:

```
Atoms:
  Button          — Running/Failed states, hover glow pulse
  StatusIndicator — Pulse animation, color by status
  Typography      — Inter (UI) + JetBrains Mono (code/metrics)

Molecules:
  ModelCard       — name, status, latency, identityToken; border glow by identity
  TaskStepBlock   — label, duration, confidence, nodeType; left-border by type
  StatusBadge     — Compact status chip

Organisms:
  Sidebar         — 260px / 72px collapsed, active item glow
  LiveExecutionPanel — Execution graph container (Planner→Architect→Dev)
  PerformanceSnapshot — Metrics aggregation view

Templates:
  DashboardLayout — 12-col grid, 1440px content width
```

### Design Tokens

```css
/* Dark-only theme */
--neutral-900: #0B0F14;  /* Base background, not pure black */
--model-blue: /* Accent for model identity */
/* Full 2026 palette in index.css */
```

### Performance Requirements
- **INP < 200ms**: Offload heavy data transformations to Web Workers
- **CLS ≤ 0.1**: Skeleton screens for all async molecules
- **Bundle size**: Regression check in CI

### Accessibility
- WCAG AA/AAA compliance
- Contrast 4.5:1 (text), 3:1 (UI elements)
- Full keyboard navigation with visible focus

### Security Baseline (Wave 1)
- **Secret Masking**: All live logs must mask API keys and session tokens
- **CSP**: Strict Content Security Policy against XSS
- **No raw credentials**: Only masked refs in `logs/`
- **Input validation**: On all external interfaces (WebSocket, adapter responses)

### Git Workflow
1. Each agent works in separate branch `swarm/task/<id>`
2. No direct merge to `main`
3. All changes merge through `staging/integration` serial queue
4. Out-of-scope changes trigger auto-reject + task retry

### Memory Log Schema

All events in `logs/` are JSONL with three record types:

```jsonc
// memory_snapshot — state after task
{ "type": "memory_snapshot", "run_id": "...", "task_id": "...", "ts": "ISO", "state": {} }

// trace_event — step inside task
{ "type": "trace_event", "run_id": "...", "task_id": "...", "ts": "ISO", "agent": "...", "action": "...", "result": "ok|error", "tokens": 0 }

// retro_metric — run summary for nightly rotation
{ "type": "retro_metric", "run_id": "...", "ts": "ISO", "tasks_total": 0, "tasks_green": 0, "cost_usd": 0.0, "models_used": [] }
```

**Retention**: 30 days raw JSONL; `retro_metric` aggregates stored indefinitely.

## Core Data Models

```typescript
// DashboardState — source of truth
interface DashboardState {
  models: Record<string, ModelIdentity>;
  activeTasks: Map<string, TaskNode>;
  connections: Connection[];
  systemHealth: 'running' | 'degraded' | 'critical';
}

interface TaskNode {
  id: string;
  type: 'planner' | 'architect' | 'developer' | 'critic';
  status: 'pending' | 'running' | 'completed' | 'failed';
  metrics: { duration: number; confidence: number };
}

// TaskSpecV1 — swarm routing source of truth
interface TaskSpecV1 {
  id: string;
  phase: 'FD' | 'LY' | 'AI' | 'ST' | 'QA';
  wave: 1 | 2 | 3 | 4 | 5;
  lane: 'builder' | 'coder' | 'reviewer' | 'specialist' | 'supervisor';
  scope: string[];
  dependencies: string[];
  design_required: boolean;
  acceptance_criteria: string[];
  budget: { max_tokens: number; max_cost_usd: number };
}
```

## Testing Strategy

| Test Type | Tool | Coverage |
|-----------|------|----------|
| Unit | Vitest | Zustand store, data transforms |
| Integration | Playwright | WebSocket data flow |
| E2E Smoke | Playwright | Execution graph render, sidebar collapse, model card update |
| Visual Regression | Chromatic | Token/molecule consistency (mandatory from Wave 2) |
| Schema Contract | JSON Schema | All contracts validated before exit 0 |
| Security | Custom audit | Secret masking, CSP header validation |

## Key Files Reference

| File | Purpose |
|------|---------|
| `PLAN.md` | Autonomous workflow plan with `/axel` execution algorithm |
| `genesis/v1/01_PRD.md` | Product requirements & user stories |
| `genesis/v1/05_TASKS.md` | WBS dependency graph & detailed task list |
| `genesis/v1/04_SYSTEM_DESIGN/ai-control-center-ui.md` | Atomic Design component specification |
| `AI_Web_Orchestrator_Production_Spec_2026/README.md` | Specification package index |

## Model & Agent Policy

**Primary workflow lanes:**

| Lane | Model | Fallback |
|------|-------|----------|
| Orchestrator | `AGENT_MODEL_ORCHESTRATOR_PRIMARY` | `AGENT_MODEL_ORCHESTRATOR_FALLBACK` |
| Builder A/B/C | `AGENT_MODEL_BUILDER_A/B/C` | — |
| Coder | `AGENT_MODEL_BUILDER_CODER` | — |
| Reviewer | `AGENT_MODEL_REVIEWER` | `AGENT_MODEL_REVIEWER_QWEN` |

**Access mode**: Hybrid `OpenRouter free + local Ollama`. Auto fallback to local on quota/network failure.
```

