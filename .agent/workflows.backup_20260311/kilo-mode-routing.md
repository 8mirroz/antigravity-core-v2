---
description: "Kilo Mode Routing: A specialized workflow utilizing mode-based execution (Architect, Code, Debug, etc.) with free models like MiniMax, Giga Potato, and Trinity."
---

# Kilo Mode Routing (Agent OS v4.1)

**Status:** Active 
**Activation:** Explicit command `/kilo` or system-level heuristic matching complex tasks requiring distinct phases.

## 1. What This Workflow Is
The Kilo Mode Routing workflow is inspired by the multi-modal interaction pattern observed in the "Kilo Code" platform. It structures complex problem-solving into distinct, isolated "modes" where specialized, highly capable (often free) models take charge of different aspects of the software development lifecycle.

## 2. The Kilo Modes & Model Assignments

This workflow dynamically assigns models based on the current mode required by the task state. The primary assignments use the `$AGENT_MODEL_KILO_*` aliases from `models.yaml`.

| Mode | Alias | Default Model | Responsibility |
|:---|:---|:---|:---|
| **Architect** | `$AGENT_MODEL_KILO_ARCHITECT` | `arcee-ai/trinity-large:free` | System design, creating ADRs, establishing contracts, and broad technical planning. |
| **Code** | `$AGENT_MODEL_KILO_CODE` | `minimax/minimax-m2.5:free` | Writing, modifying, and refactoring concrete implementations. The "workhorse" mode. |
| **Debug** | `$AGENT_MODEL_KILO_DEBUG` | `giga-potato-thinking:free` | Deep exploration of complex bugs. Uses "thinking" reasoning models to trace difficult edge cases. |
| **Review** | `$AGENT_MODEL_KILO_REVIEW` | `giga-potato:free` | Performing local code reviews and security/architecture audits of produced code. |
| **Orchestrator** | `$AGENT_MODEL_KILO_ORCHESTRATOR` | `deepseek/deepseek-v3:free` | Task decomposition and coordination across multiple other modes. |
| **Ask** | `$AGENT_MODEL_KILO_ASK` | `google/gemini-2.0-flash-exp:free` | Read-only mode for querying the codebase, getting explanations, and exploring without making changes. |

## 3. Workflow Execution Path

When `/kilo` is triggered:
1. **Initialize (Orchestrator Mode)**: The Orchestrator evaluates the user request and breaks it down into phases.
2. **Plan (Architect Mode)**: If new systems are being built, the Architect defines the structure and interfaces.
3. **Implement (Code Mode)**: The Code model iterates through the files to write the logic.
4. **Iterate (Debug/Review Mode)**: The Review model checks the code. If tests fail or bugs are found, the Debug model is invoked for deep reasoning before returning to Code mode for the fix.
5. **Finalize**: The Orchestrator validates the completion criteria and updates the knowledge items.

## 4. Guidelines for Use
- Keep each mode strictly within its responsibility. Do not use the Architect to write CSS tweaks; do not use Code mode to define a new DB schema without an Architect's plan.
- The `Ask` mode should purely leverage tools like `grep_search` and `mcp_context` to fetch data and explain it.
- Escalations from this free-model swarm path naturally fall back to the premium Council models if the Debug mode fails repeatedly (e.g., > 3 attempts).
