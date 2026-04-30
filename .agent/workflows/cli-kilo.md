# Kilo (Kilo Code) CLI Workflow

**Status:** ⚠️ Requires Config  
**Version:** 0.26.1  
**Best For:** C2-C5 tasks, mode-based delegation, parallel execution

---

## Overview

Kilo Code is an AI-powered coding assistant with a unique **mode-based architecture**. Different modes specialize in different aspects of software development, enabling precise task routing.

---

## Installation

```bash
npm install -g kilocode
```

---

## Quick Start

### First-Time Setup
```bash
kilo
# Interactive provider selection
```

### Auto Mode with YOLO
```bash
kilo --auto --yolo "<prompt>"
```

### Mode-Specific Execution
```bash
kilo --auto --mode code "<prompt>"
```

### Parallel Branch Mode
```bash
kilo --auto --parallel "<prompt>"
# Creates and works on separate git branch
```

---

## Agent OS Integration

### Mode System

| Mode | Purpose | Best For | Recommended Model |
|------|---------|----------|-------------------|
| **architect** | System design, ADRs | C4-C5 planning | `arcee-ai/trinity-large:free` |
| **code** | Implementation | C2-C4 coding | `minimax/minimax-m2.5:free` |
| **ask** | Read-only exploration | Research | `google/gemini-2.0-flash-exp:free` |
| **debug** | Deep bug investigation | Complex issues | `giga-potato-thinking:free` |
| **orchestrator** | Task decomposition | C4-C5 coordination | `deepseek/deepseek-v3:free` |
| **review** | Code review | C3-C5 validation | `giga-potato:free` |

### Task Routing

| Complexity | Kilo Mode | Command |
|------------|-----------|---------|
| C1 (Trivial) | Not Recommended | Use opencode |
| C2 (Simple) | Code Mode | `kilo --auto --mode code "<prompt>"` |
| C3 (Medium) | Code + Review | `kilo --auto --mode code` + `--mode review` |
| C4 (Complex) | Orchestrator | `kilo --auto --mode orchestrator "<prompt>"` |
| C5 (Critical) | Full Cycle | architect → code → debug → review |

### Workflow Steps

#### C2 Fast Path (Code Mode)
```
1. Configure provider
2. Execute: kilo --auto --mode code "<prompt>"
3. Verify output
4. Mark complete
```

#### C3 Quality Path (Code + Review)
```
1. Execute: kilo --auto --mode code "<prompt>"
2. Execute: kilo --auto --mode review "Review changes"
3. If issues: kilo --auto --mode code "Fix: <issue>"
4. Mark complete
```

#### C4 Complex Path (Orchestrator)
```
1. Execute: kilo --auto --mode orchestrator "<task>"
2. Review decomposition
3. Execute each subtask in code mode
4. Execute: kilo --auto --mode review "Final review"
5. Mark complete
```

#### C5 Critical Path (Full Cycle)
```
1. Execute: kilo --auto --mode architect "Design: <task>"
2. Review architecture
3. Execute: kilo --auto --mode code "Implement design"
4. Execute: kilo --auto --mode debug "Test edge cases"
5. Execute: kilo --auto --mode review "Security audit"
6. Human audit required
7. Mark complete
```

---

## Command Reference

### Core Commands
```bash
# Interactive (first-time setup)
kilo

# Auto mode with yolo
kilo --auto --yolo "<prompt>"

# Specific mode
kilo --auto --mode <mode> "<prompt>"

# Parallel branch
kilo --auto --parallel "<prompt>"

# JSON I/O mode
kilo --auto --json-io "<prompt>"

# Continue last conversation
kilo --auto --continue "<prompt>"
```

### Mode Commands
```bash
# Architect mode (design)
kilo --auto --mode architect "Design a REST API for user management"

# Code mode (implementation)
kilo --auto --mode code "Implement the user API endpoints"

# Ask mode (exploration)
kilo --auto --mode ask "How is authentication implemented?"

# Debug mode (troubleshooting)
kilo --auto --mode debug "Why does the test fail on edge case?"

# Orchestrator mode (coordination)
kilo --auto --mode orchestrator "Break down this feature into tasks"

# Review mode (audit)
kilo --auto --mode review "Review for security vulnerabilities"
```

---

## Configuration

### Provider Selection
On first run, Kilo prompts for provider:
```
? Select an AI provider:
❯ Kilo Gateway
  Anthropic
  OpenAI
  Google Gemini
  Amazon Bedrock
  ...
```

### Config File (~/.kilo/config.json)
```json
{
  "provider": "Kilo Gateway",
  "model": "minimax-m2.5-free",
  "auto_approve": true,
  "workspace": "/path/to/workspace"
}
```

### Environment Variables
```bash
export KILO_PROVIDER=Kilo\ Gateway
export KILO_MODEL=minimax-m2.5-free
```

---

## Examples

### Architecture Design
```bash
kilo --auto --mode architect "Design a microservices architecture for e-commerce"
# Produces ADR-style design document
```

### Implementation
```bash
kilo --auto --mode code "Create the product service with CRUD operations"
# Implements all endpoints
```

### Debug Complex Issue
```bash
kilo --auto --mode debug "Investigate race condition in checkout flow"
# Deep analysis with reasoning model
```

### Code Review
```bash
kilo --auto --mode review "Review PR for security issues"
# Comprehensive security audit
```

### Parallel Development
```bash
kilo --auto --parallel "Add user authentication feature"
# Creates feature-auth branch, implements, commits
```

---

## Unique Features

### 1. Mode-Based Delegation
```
Each mode uses specialized prompts and models:
- Architect: System thinking, trade-off analysis
- Code: Implementation focus, best practices
- Debug: Deep reasoning, step-by-step analysis
- Review: Security, performance, maintainability
```

### 2. Parallel Branch Execution
```bash
kilo --auto --parallel "<task>"
# Automatically:
# 1. Creates new branch
# 2. Implements changes
# 3. Commits work
# 4. Returns to main branch
```

### 3. JSON I/O Mode
```bash
kilo --auto --json-io "<prompt>"
# Machine-readable output for automation
```

---

## Best Practices

1. **Use Architect for C4-C5**
   - Design first, code second
   - Prevents costly refactors

2. **Always Review C3+**
   - `kilo --mode review` catches issues
   - Security and performance checks

3. **Parallel for Features**
   - Use `--parallel` for isolated work
   - Clean git history

4. **Debug Mode for Hard Bugs**
   - Uses reasoning models
   - Worth the extra time

---

## Troubleshooting

### Error: Configuration cancelled
```
Solution: Run interactive first
kilo
# Select provider interactively
```

### Error: Model not available
```
Solution: Switch to free model
kilo --auto --model minimax-m2.5-free "<prompt>"
```

### Error: Git required for parallel
```
Solution: Initialize git
git init
```

---

## Integration with Agent OS

### swarmctl.py Integration
```python
def run_kilo(prompt, mode=None, parallel=False):
    cmd = ["kilo", "--auto"]
    if mode:
        cmd.extend(["--mode", mode])
    if parallel:
        cmd.append("--parallel")
    cmd.append(prompt)
    return subprocess.run(cmd, capture_output=True, text=True)
```

### Workflow Registration
```yaml
# .agent/workflows/kilo-mode-routing.yaml
name: kilo-mode-routing
cli: kilo
auto_flag: "--auto"
yolo_flag: "--yolo"
mode_flag: "--mode"
modes:
  - architect
  - code
  - ask
  - debug
  - orchestrator
  - review
tier_support: [C2, C3, C4, C5]
parallel_support: true
```

---

## Performance Benchmarks

| Metric | Value |
|--------|-------|
| Cold Start | ~3s |
| First Token | ~1s |
| Average Task (C2) | 25-45s |
| Architect Mode | 60-120s |
| Debug Mode | 90-180s |
| Token Cost | Free (with free models) |

---

## Mode Selection Guide

| Task Type | Recommended Mode |
|-----------|------------------|
| New feature design | architect |
| Implement function | code |
| Understand codebase | ask |
| Fix failing test | debug |
| Break down epic | orchestrator |
| Pre-merge check | review |

---

## Related Workflows

- `cli-opencode` — Simpler free alternative
- `cli-qwen` — Better type hints
- `cli-codex` — Premium with syntax verification
