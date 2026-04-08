# Agent System Architecture
This document describes the high-level architecture of the Unified Agent Registry.

## Core Layers
- **Orchestrator**: Routing and core configurations (`configs/orchestrator/`).
- **Registry**: The canonical, runtime-agnostic representation of Agents, Skills, Workflows (`configs/registry/`).
- **Adapters**: Runtime-specific integration mappings for Antigravity and Hermes (`configs/adapters/`).
- **Schemas**: JSON-schema definitions for enforcing integrity (`configs/schemas/`).

## Execution Flow
1. A goal is routed via the Orchestrator.
2. The Workflow is loaded from the Canonical Registry.
3. Relevant Agents and Skills are materialized through the runtime Adapters.
4. The system executes the task following `allowed_phases`.
