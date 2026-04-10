---
created: DATE
type: test-harness
tags: [testing, validation, sandbox]

# Candidate Test Harness

## Testing Protocol

### For Config Changes
1. Copy current config to sandbox/
2. Apply candidate change
3. Validate YAML/JSON syntax
4. Check for conflicts with existing settings
5. Run consistency checkers
6. If all pass → mark as "test_passed"

### For Workflow Changes
1. Create workflow in sandbox workflow directory
2. Validate markdown structure
3. Check model alias references
4. Verify no circular dependencies
5. If all pass → mark as "test_passed"

### For Skill Additions
1. Install skill in sandbox skills directory
2. Validate SKILL.md format
3. Check for trigger conflicts
4. Verify no duplicate names
5. If all pass → mark as "test_passed"

### For MCP Server Additions
1. Test MCP server connectivity
2. Verify tool schema
3. Check path validation
4. Test with a simple tool call
5. If all pass → mark as "test_passed"

## Test Results
| Candidate ID | Config Test | Syntax Test | Conflict Test | Result |
|-------------|------------|-------------|---------------|--------|
| ... | ... | ... | ... | PASS/FAIL |
