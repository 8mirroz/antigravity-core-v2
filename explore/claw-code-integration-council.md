# Claw-Code Integration Council

## Context Summary

### Claw-Code Capabilities (from ultraworkers/claw-code)
- **Rust-based CLI agent harness** for autonomous AI-driven code execution
- **40+ built-in tools**: Bash, ReadFile, WriteFile, EditFile, GlobSearch, GrepSearch, WebSearch, WebFetch, Agent, TodoWrite, NotebookEdit, Skills, Task/Team/Cron/MCP/LSP tools
- **Plugin system** with hooks (PreToolUse, PostToolUse, PostToolUseFailure), lifecycle (Init, Shutdown), custom tools, custom commands
- **Worker state machine**: Spawning → TrustRequired → ReadyForPrompt → PromptAccepted → Running → Finished/Failed
- **Lane events**: Typed event schema (Started/Blocked/Failed/Finished) for machine-readable orchestration
- **Recovery recipes**: Automatic recovery for trust prompts, prompt misdelivery, stale branches, compile failures, MCP handshake failures
- **Branch lock protocol**: Detects same-branch/same-scope collisions in parallel lanes
- **Session persistence**: Turns persisted under `.claw/sessions/` with resume support
- **Config hierarchy**: 5-level merge precedence
- **Permission modes**: read-only, workspace-write, danger-full-access
- **Provider backends**: Anthropic, xAI, OpenAI-compatible (OpenRouter, Ollama)
- **Plugin manifest** (`plugin.json`): name, version, description, permissions, hooks, lifecycle, tools, commands
- **Ecosystem**: oh-my-codex (workflow/plugin layer), clawhip (event/notification router), oh-my-openagent (multi-agent coordination)

### Antigravity Core Capabilities
- **Unified Router**: 5-tier task classification (C1–C5) with model routing
- **MCP Servers**: Model Context Protocol servers for filesystem, memory, search
- **Workflow Engine**: 42 workflow files for automated task execution
- **Agent Memory**: BM25-indexed semantic retrieval system + Obsidian integration
- **Design System**: Premium UI component library
- **Role Contracts**: 7 YAML-defined agent roles (architect, council, design_lead, engineer, orchestrator, reviewer, routine_worker)
- **Skills System**: 29 skills (8 domain + 21 superpowers) with triggers, publishing, and smart matching
- **CLI Tool Integration**: 6 CLI tools (opencode, qwen, codex, kilo, cline, kiro)
- **Swarm Coordination**: Multi-agent execution with planning and review

## Integration Opportunity Areas

1. **MCP Server Integration** - claw-code as an MCP server provider
2. **Plugin System Integration** - leverage claw-code's plugin hooks system
3. **Workflow Engine Integration** - use claw-code as an execution engine for workflows
4. **Skills System Enhancement** - combine claw-code skills with antigravity skills
5. **Recovery & Resilience** - use claw-code's recovery recipes and state machine
6. **Parallel Swarm Enhancement** - use claw-code's lane events and branch lock protocol
7. **LSP Integration** - leverage claw-code's built-in LSP client
8. **Task/Team/Cron Registries** - use claw-code's built-in orchestration tools
9. **Container-First Deployment** - use claw-code's Containerfile for agent deployment
10. **Permission & Trust System** - use claw-code's permission modes and trust flow

## Task for Council Members

Each council member should analyze these opportunity areas and propose the **most impactful** integration approach. Consider:
- **Feasibility**: How hard is it to implement?
- **Impact**: How much value does it add?
- **Uniqueness**: Is this a capability we don't currently have?
- **Future-proof**: Will this be valuable 1-2 years from now?

Present your top integration recommendation with:
1. Name and description
2. How it works (architecture)
3. Why it's genius (unique value)
4. Implementation roadmap
5. Expected outcomes
