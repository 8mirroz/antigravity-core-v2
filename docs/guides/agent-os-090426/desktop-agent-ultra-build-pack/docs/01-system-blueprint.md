# Desktop Agent System Blueprint

## Goal
Build a production-grade AI desktop agent that can:
- observe the screen
- act with mouse and keyboard
- open and navigate applications
- recover from common GUI failures
- learn repeated workflows from demonstrations
- promote reliable workflows into reusable skills
- operate under strong safety and approval policies

## Core architecture

### Layer 1 — Orchestrator
Responsible for:
- task intake
- decomposition into steps
- routing between tool/API/MCP and GUI execution
- selecting the right model and policy mode
- enforcing action budgets, rollback rules, and stop conditions

### Layer 2 — Planner
Responsible for:
- converting the user goal into a task graph
- tracking state, subgoals, prerequisites, and completion checks
- generating fallback plans when UI structure changes

### Layer 3 — Perception
Responsible for:
- screenshot capture
- OCR / visual understanding
- window detection
- landmark detection
- UI state diffing
- dialog and error recognition

### Layer 4 — Action runtime
Responsible for:
- moving mouse
- clicking
- dragging
- scrolling
- typing
- hotkeys
- clipboard operations
- app launch / focus / window management

### Layer 5 — Skill memory
Responsible for:
- storing stable workflows
- linking workflows to apps and contexts
- deciding whether to reuse or learn anew
- promotion from candidate skill to stable skill after replay validation

### Layer 6 — Demonstration learning
Responsible for:
- recording a human-performed task
- extracting atomic actions and landmarks
- clustering repeated demonstrations
- compiling candidate skills
- validating skills across UI variance

### Layer 7 — Policy and governance
Responsible for:
- app allowlists and denylists
- risk classification
- human confirmation for destructive actions
- trace logging
- screenshot evidence
- emergency stop

## Operating philosophy

### Preferred routing order
1. Native tool / API / MCP
2. File-system or scripting automation
3. Accessibility/UI automation primitives
4. Screen-based computer use
5. Ask for human confirmation when unsafe or ambiguous

### Why this order
Pure GUI control is flexible but more fragile. Native interfaces are faster, cheaper, and more reliable.

## Runtime modes

### Guided mode
Human reviews major transitions and risky steps.

### Semi-autonomous mode
The agent can complete bounded workflows within approved apps and budget limits.

### Autonomous batch mode
The agent runs only on pre-approved skills, app profiles, and policies with full audit logging.

## Production requirements
- full action trace for every run
- screenshot before and after risky actions
- explicit handling for password fields and payment forms
- budget limits for clicks, text input length, and application switching
- deterministic logs and reproducible replay metadata
- benchmark suite before enabling autonomous mode
