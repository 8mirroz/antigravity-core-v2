# Implementation Roadmap

## Phase 0 — Constraints and decisions
Lock these first:
- target OS: macOS first
- single monitor or multi-monitor
- allowed apps for v1
- allowed actions for v1
- models and providers
- trace storage format
- emergency stop behavior

## Phase 1 — Core runtime
Deliverables:
- screen capture service
- action executor
- active window tracker
- keyboard / mouse abstraction
- trace logger
- minimal planner loop
- human approval gate

Exit criteria:
- agent can open approved apps
- agent can type, click, scroll, and use hotkeys
- every action produces a trace entry

## Phase 2 — Perception and grounding
Deliverables:
- OCR and landmark extraction
- UI state diffing
- modal/error detector
- retry heuristics
- app-aware landmark memory

Exit criteria:
- agent can recover from simple modals
- agent can detect when UI changed unexpectedly
- agent can verify that an action took effect

## Phase 3 — Skill system
Deliverables:
- skill registry
- skill schemas
- candidate-to-stable promotion flow
- skill versioning
- replay runner

## Phase 4 — Demonstration learning
Deliverables:
- recorder for mouse, keyboard, screenshots, active app metadata
- demo parser
- action clustering
- candidate skill generator
- human review interface

## Phase 5 — Safety and governance
Deliverables:
- risk engine
- app allowlist / denylist
- sensitive field detector
- kill switch
- rollback policy
- audit reports

## Phase 6 — Evaluation
Deliverables:
- benchmark suite
- app-specific tests
- recovery tests
- regression tracking
- monthly review process
