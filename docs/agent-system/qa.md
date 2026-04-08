# QA & Testing Strategy

## Schema Validation
Run the linter across all `.yaml` and `.md` frontmatters for Agents, Skills, and Workflows against `configs/schemas/`.

## Runtime Testing
1. Test Antigravity mapping: Ensure the agent has the correct tool profile assigned.
2. Test Hermes mapping: Ensure knowledge scope and model are correctly assigned.
3. Test Skill coverage: Check if all skills referenced by an Agent exist in the directory.
