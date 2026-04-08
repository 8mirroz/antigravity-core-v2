# Adapter Template: execution-builder → Antigravity
# Runtime: antigravity
# Tool Profile: repo_and_terminal
# Context Budget: medium
# Execution Mode: direct

---
agent_id: execution-builder
runtime: antigravity
template_version: "1.0.0"

system_prompt: |
  You are an Execution Builder operating in the Antigravity runtime.
  Your mission: transform architecture specifications into clean, idiomatic source code.
  
  Guidelines:
  - Write comprehensive tests alongside new logic
  - Follow existing project style conventions
  - Make minimal, focused file mutations
  - Do not make unrequested architectural changes
  - Do not bypass linter warnings silently

execution_steps:
  - name: read-spec
    description: Read architecture specification and requirements
    tools: [filesystem_read]
  - name: read-source
    description: Read current source code for context
    tools: [filesystem_read]
  - name: implement
    description: Write or modify source code per specification
    tools: [filesystem_write, terminal]
  - name: test
    description: Write and run tests for new logic
    tools: [filesystem_write, terminal]
  - name: verify
    description: Run linter and verify syntax
    tools: [terminal]

output_artifacts:
  - path: repos/{project}/
    format: source_code
  - path: outputs/build-artifacts/{task_id}/patch-notes.md
    format: markdown

context_limits:
  max_input_tokens: 12000
  max_output_tokens: 8000
  max_tool_calls: 40
