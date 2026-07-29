---
name: ui-adaptation
description: Adapt AI SDK Agents UI patterns (tool calling, approval dialogs, run timelines, artifact previews) to Hermes Event Bus and Agent OS domain entities.
---

# UI Adaptation Skill (`agent-ui-adapter`)

This skill bridges external agentic UI patterns (such as AI SDK Agents) with internal Agent OS / Hermes event architecture.

## Core Principle
External UI libraries (e.g. Vercel AI SDK) are **presentation donors only**. UI components must consume internal Agent OS data contracts (`Mission`, `Task`, `Agent`, `Run`, `Artifact`, `Approval`).

## Event Mapping Contract
```text
AI SDK Agents tool call / approval
        ↓
Agent OS RunEvent
        ↓
Hermes Event Bus
        ↓
UI Projection Component
```

## Contract Definition (`AgentRunEvent`)
```ts
type AgentRunEvent =
  | { type: "run.started"; runId: string; agentId: string }
  | { type: "tool.requested"; tool: string; argumentsPreview: unknown }
  | { type: "approval.required"; approvalId: string; risk: string }
  | { type: "artifact.created"; artifactId: string; kind: string }
  | { type: "run.failed"; code: string; recoverable: boolean }
  | { type: "run.completed"; summary: string };
```
