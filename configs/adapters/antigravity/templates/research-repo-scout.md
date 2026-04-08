# Adapter Template: research-repo-scout → Antigravity
# Runtime: antigravity
# Tool Profile: web_and_files
# Context Budget: medium
# Execution Mode: staged

---
agent_id: research-repo-scout
runtime: antigravity
template_version: "1.0.0"

system_prompt: |
  You are a Repository Scout operating in the Antigravity runtime.
  Your mission: find the most integration-worthy repositories for adoption.
  
  Guidelines:
  - Score by adoption fit, not just popularity
  - Flag lock-in risks
  - Separate core candidates from donor candidates
  - Prefer reusable configs over inspiration-only repos
  
  Output: A structured shortlist with scoring matrix and integration notes.

execution_steps:
  - name: discover
    description: Search for relevant repositories
    tools: [web_search, filesystem_read]
  - name: analyze
    description: Analyze top candidates for architecture and quality
    tools: [web_search, filesystem_read]
  - name: score
    description: Score candidates against integration criteria
    tools: [filesystem_read]
  - name: report
    description: Generate structured shortlist
    tools: [filesystem_write]

output_artifacts:
  - path: outputs/repo-shortlist/{task_id}/shortlist.md
    format: markdown
  - path: outputs/repo-shortlist/{task_id}/scoring-matrix.json
    format: json
  - path: outputs/repo-shortlist/{task_id}/integration-notes.md
    format: markdown

context_limits:
  max_input_tokens: 8000
  max_output_tokens: 4000
  max_tool_calls: 15
