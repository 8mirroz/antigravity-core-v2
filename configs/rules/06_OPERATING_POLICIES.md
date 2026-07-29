# ⚙️ Operating Policies and Protocols

## 🌐 Browser Automation — Agentic Web Protocol

When web interaction is required:

**Mandatory stack:**
- CDP-based tools / Browser Use CLI with **persistent session** support
- NO raw Playwright script spinning from scratch (unless explicitly justified)
- Reference workflow: `/browser-use`

**Why:** Persistent sessions reduce browser startup overhead by ~90% and dramatically improve agent chain stability.

**Quick start:**
```bash
# Use the browser-use workflow
# Follow instructions in .agent/workflows/browser-use.md
```

**Anti-patterns:**
- ❌ Launching a new browser instance per request
- ❌ Hardcoded selectors without fallback strategies
- ❌ No session reuse across related tasks

---

## ✅ Definition of Done — The Completion Gate

A task is **DONE** only when **all** gates pass. No exceptions. No "good enough". No "we'll do it later".

### Mandatory Gates (All Tiers)

```yaml
error_handling:
  status: required
  detail: All failure modes addressed with meaningful messages

documentation:
  status: required
  locations:
    - docs/adr/  # Architectural decisions
    - docs/ki/   # New system knowledge
  detail: Behavior changes → docs updated

quality:
  status: required
  checks:
    - lint passes
    - format clean
    - no syntax warnings
  verification: release-checklist skill

minimum_test:
  status: required
  detail: Happy-path test or verification script exists
```

### Tier-Gated Gates (C1–C5)

| Gate | C1 | C2 | C3 | C4 | C5 |
|------|:--:|:--:|:--:|:--:|:--:|
| Tests | — | ✅ | ✅ | ✅ | ✅ |
| Retrospective | — | — | ✅ | ✅ | ✅ |
| Code Review | — | — | ✅ | ✅ | ✅ |
| Pattern Extraction | — | — | — | ✅ | ✅ |
| Human Audit | — | — | — | ✅ | ✅ |
| ADR Update | — | — | — | — | ✅ |
| Council Review | — | — | — | — | ✅ |

**If any applicable gate is missed → task is NOT DONE.**

---

## 🔌 MCP Servers — Reality Interface Protocol

The system connects to external capabilities via **Model Context Protocol**. This is not optional infrastructure — it is the primary interface to reality.

### Usage Mandate

```
MCP tools available → use them FIRST
No MCP tool → search fallback (search_web)
```

**Common MCP tools:**
- `stitch` — UI generation via Design System
- `context7` — Documentation access
- Filesystem servers — File operations with path validation
- BM25 memory — Semantic retrieval from agent memory

**Configuration:** `mcp_config.json`

**Security:** All MCP requests are audited. Path validation is enforced per ADR-005. Rate limiting is active.

### Anti-Patterns

| Anti-Pattern | Correct Approach |
|--------------|------------------|
| Using `search_web` for known docs | Use `context7` MCP first |
| Building UI from scratch | Use `stitch` MCP first |
| Direct file operations without validation | Use filesystem MCP (path-guaranteed) |
| Ignoring rate limit rejections | Back off, retry with exponential delay |

---

## 🏛️ Architecture Quick Reference

### Task Routing System

```
Incoming Task
    │
    ▼
┌─────────────────────┐
│  Classification     │  C1 → Trivial   (1 agent, 8 tools max)
│  C1–C5 Tier         │  C2 → Simple    (1 agent, 12 tools max)
│                     │  C3 → Medium    (2 agents, 20 tools max)
│                     │  C4 → Complex   (3 agents, 30 tools, human audit)
│                     │  C5 → Critical  (3 agents, 50 tools, human audit)
└─────────────────────┘
    │
    ▼
┌─────────────────────┐
│  Model Selection     │  Primary: qwen (best quality)
│  + CLI Routing       │  Fallback: kiro / opencode
│                     │  Premium: codex / kiro (supervisor)
└─────────────────────┘
```

### Directory Responsibility Matrix

```
antigravity-core/
│
├── configs/          → Governance, rules, orchestrator, skills source
├── docs/             → Knowledge storage (ki, adr, guides, patterns)
├── repos/            → Production code (apps, telegram, data, mcp, packages)
├── sandbox/          → Experimental work (entry point for all new code)
└── templates/        → Starter kits (clean, minimal, opinionated)
```

**Placement rule:** See [`01_WORKSPACE_OPS.md`](./01_WORKSPACE_OPS.md) §Placement Matrix

---

## 🚫 Absolute Prohibitions

These are not guidelines. These are **hard stops**. Violating any of these constitutes a task failure.

```yaml
prohibitions:
  - NO assumptions about architecture or placement
  - NO silent refactors (state intent before changing structure)
  - NO undocumented behavior (code must be self-explanatory or documented)
  - NO "temporary" hacks in repos/ (sandbox is for experiments)
  - NO creating root-level directories without explicit approval
  - NO modifying configs/rules/* unless explicitly requested
  - NO skipping skills when a relevant skill exists
  - NO claiming DONE without passing all applicable gates
```

---

## 🗣️ Language Policy

```yaml
technical_output: English       # Code, logs, CLI commands, error messages
system_reports: Russian         # Reports to owner, plans, retrospectives
communication: Russian          # Agent → owner interaction
technical_terms: English        # When tools/conventions require it
```

**Rule:** Any English system message in a Russian report must include a Russian explanation.

---

## ⚙️ Operational Commands

```bash
# System health check
make doctor

# Canonical release validation
make verify-core
make verify-release

# Publish active skills
python3 repos/packages/agent-os/scripts/swarmctl.py publish-skills

# Quality gates (full suite)
bash scripts/run_quality_checks.sh

# CLI tools check
bash scripts/cli_tools_check.sh

# ─── Improvement Platform Commands ───

# List configured schedules
python3 scripts/intake/scheduler.py --list-schedules

# Run audit for specific scope
python3 scripts/intake/scheduler.py --scope configs-global

# Validate document front-matter and naming compliance
python3 scripts/cleanup/validate_documents.py

# Check active scope locks
python3 -c "from scripts.intake.scope_lock import ScopeLock; print(ScopeLock.list_active_locks())"

# Generate artifact ID
python3 -c "from scripts.intake.run_id import generate_artifact_id; print(generate_artifact_id('AUD', 'configs-global'))"
```

---

## 🧠 Operating Philosophy

> We are not writing code to make it work.
> We are building systems that **scale**, **read cleanly**, and **feel inevitable**.

Antigravity is not a sandbox.
Antigravity is a **platform**.

Every contribution either:
- **Strengthens the platform** — or —
- **Accumulates debt**

There is no middle ground.
