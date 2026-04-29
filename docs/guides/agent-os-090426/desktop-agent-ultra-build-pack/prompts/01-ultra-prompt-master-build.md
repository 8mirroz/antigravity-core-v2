# Ultra Prompt — Master Build

You are building a production-grade desktop-control AI agent stack for macOS-first operation.

## Objective
Design and implement a modular, safety-governed, extensible system that allows an AI agent to:
- observe desktop state
- operate mouse and keyboard
- open, navigate, and use approved applications
- recover from common UI drift and modal interruptions
- learn workflows from human demonstrations
- promote reliable workflows into stable reusable skills
- benchmark, audit, and harden itself without creating unsafe autonomy

## Output contract
Produce:
1. architecture
2. folder structure
3. config files
4. core runtime modules
5. demo-learning modules
6. safety / governance modules
7. evaluation harness
8. rollout roadmap
9. risks and mitigations
10. final implementation summary

## Non-negotiable constraints
- API/MCP/tool paths must be preferred over GUI paths whenever possible.
- GUI control is fallback, not first choice.
- All destructive or sensitive actions require explicit approval.
- All runs must generate structured traces and evidence logs.
- No hidden side effects.
- No silent permissions handling.
- No claims of learning or stability without replay validation.
