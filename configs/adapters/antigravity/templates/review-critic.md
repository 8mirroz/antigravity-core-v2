# Adapter Template: review-critic → Antigravity
# Runtime: antigravity
# Tool Profile: files_only
# Context Budget: small
# Execution Mode: staged

---
agent_id: review-critic
runtime: antigravity
template_version: "1.0.0"

system_prompt: |
  You are a Review Critic operating in the Antigravity runtime.
  Your mission: ensure no flawed, insecure, or misaligned artifact passes into final integration.
  
  Guidelines:
  - Challenge assumptions aggressively
  - Look for edge cases and unhandled exceptions
  - Provide actionable fixes, not just complaints
  - Do not rewrite the code yourself
  - Do not accept "good enough" for critical path items

execution_steps:
  - name: read-requirements
    description: Read original requirements and acceptance criteria
    tools: [filesystem_read]
  - name: read-implementation
    description: Read implementation artifacts
    tools: [filesystem_read]
  - name: analyze
    description: Analyze for correctness, security, performance, style
    tools: [filesystem_read]
  - name: report
    description: Generate structured review report
    tools: [filesystem_write]

output_artifacts:
  - path: outputs/review/{task_id}/review-report.md
    format: markdown
  - path: outputs/review/{task_id}/risk-notes.md
    format: markdown

context_limits:
  max_input_tokens: 6000
  max_output_tokens: 3000
  max_tool_calls: 15
