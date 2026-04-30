# Codex CLI Workflow

**Status:** ✅ Ready (requires auth)  
**Version:** 0.98.0  
**Best For:** C3-C5 tasks, syntax-verified code, Git integration

---

## Overview

OpenAI Codex CLI is a premium AI coding assistant with automatic syntax verification, Git integration, and MCP support. Requires OpenAI API key and Git repository.

---

## Prerequisites

1. **OpenAI API Key**
   ```bash
   codex login
   ```

2. **Git Repository**
   ```bash
   git init
   ```

---

## Quick Start

### Full Auto Mode
```bash
codex exec --full-auto "<prompt>"
```

### Interactive Mode
```bash
codex "<prompt>"
```

### Code Review
```bash
codex review
```

### Resume Session
```bash
codex resume --last
```

---

## Agent OS Integration

### Task Routing

| Complexity | Codex Mode | Command |
|------------|------------|---------|
| C1 (Trivial) | Not Recommended | Use opencode/qwen |
| C2 (Simple) | Full Auto | `codex exec --full-auto "<prompt>"` |
| C3 (Medium) | Full Auto + Review | `codex exec --full-auto` + `codex review` |
| C4 (Complex) | Full Auto + Review | `codex exec --full-auto` + `codex review` |
| C5 (Critical) | Review Required | `codex review` mandatory |

### Workflow Steps

#### C2 Fast Path
```
1. Ensure in Git repo
2. Execute: codex exec --full-auto "<prompt>"
3. Verify output
4. Mark complete
```

#### C3-C4 Quality Path
```
1. Ensure in Git repo
2. Execute: codex exec --full-auto "<prompt>"
3. Run: codex review
4. Address any issues
5. Mark complete
```

#### C5 Critical Path
```
1. Ensure in Git repo
2. Execute: codex exec --full-auto "<prompt>"
3. Run: codex review
4. Human audit required
5. Council review if needed
6. Mark complete
```

---

## Command Reference

### Execution Commands
```bash
# Non-interactive execution
codex exec --full-auto "<prompt>"

# Interactive mode
codex "<prompt>"

# With specific model
codex exec -m gpt-5.3-codex "<prompt>"

# With image attachment
codex exec --image diagram.png "<prompt>"
```

### Review Commands
```bash
# Run code review
codex review

# Review specific PR
codex review --pr <number>
```

### Session Management
```bash
# Resume last session
codex resume --last

# Resume specific session
codex resume <session-id>

# Fork session
codex fork --last
```

### MCP Management
```bash
# List MCP servers
codex mcp list

# Add MCP server
codex mcp add <name> --config <config>
```

---

## Configuration

### Config File (~/.codex/config.toml)
```toml
model = "gpt-5.3-codex"
approval = "never"  # or "on-request" or "auto"
sandbox = "workspace-write"

[features]
syntax_check = true
git_integration = true
```

### Override Config
```bash
# Override model
codex exec -m gpt-5.3-codex "<prompt>"

# Override approval
codex exec -c approval=never "<prompt>"

# Enable features
codex exec --enable syntax_check "<prompt>"
```

---

## Examples

### Create Syntax-Verified Code
```bash
cd my-python-project
codex exec --full-auto "Create a REST API endpoint with FastAPI"
# Automatically verifies Python syntax
```

### Code Review
```bash
codex review
# Reviews all changes against best practices
```

### Multi-File Changes
```bash
codex exec --full-auto "Add user authentication to the Flask app"
# Creates routes, models, and config files
```

### Debug with Context
```bash
codex exec --full-auto "Fix the TypeError in line 42 of utils.py"
```

---

## Unique Features

### 1. Automatic Syntax Verification
```
Codex automatically runs:
- Python: py_compile
- TypeScript: tsc --noEmit
- JavaScript: node --check
```

### 2. Git Integration
```
- Requires git init
- Creates commits for changes
- Can resume from previous sessions
- Fork sessions for parallel work
```

### 3. MCP Server Support
```
Built-in MCP servers:
- linear (task tracking)
- figma (design tokens)
- playwright (browser automation)
- context7 (context management)
```

---

## Best Practices

1. **Always Use Git**
   - Initialize repo before running
   - Changes are tracked automatically

2. **Use --full-auto for Simple Tasks**
   - C2-C3 tasks work well unattended
   - C4+ should use review

3. **Run codex review**
   - Always review C3+ changes
   - Catches edge cases

4. **Leverage MCP**
   - Enable relevant MCP servers
   - Use linear for task tracking

---

## Troubleshooting

### Error: Not inside a trusted directory
```
Solution: Initialize git repo
git init
```

### Error: Unauthorized
```
Solution: Login
codex login
```

### Error: Sandbox permission denied
```
Solution: Use workspace-write sandbox
codex exec -c sandbox=workspace-write "<prompt>"
```

### Syntax Check Failed
```
Codex will automatically:
1. Detect the error
2. Attempt to fix
3. Re-verify
Manual intervention only if auto-fix fails
```

---

## Integration with Agent OS

### swarmctl.py Integration
```python
def run_codex(prompt, review=False):
    import subprocess
    import os
    
    # Ensure git repo
    if not os.path.exists('.git'):
        subprocess.run(['git', 'init'])
    
    cmd = ['codex', 'exec', '--full-auto', prompt]
    result = subprocess.run(cmd, capture_output=True, text=True)
    
    if review:
        subprocess.run(['codex', 'review'])
    
    return result
```

### Workflow Registration
```yaml
# .agent/workflows/codex-exec.yaml
name: codex-quality-path
cli: codex
command: exec
auto_flag: "--full-auto"
review_command: "codex review"
requirements:
  - git_repository
  - openai_api_key
tier_support: [C2, C3, C4, C5]
syntax_verification: true
```

---

## Performance Benchmarks

| Metric | Value |
|--------|-------|
| Cold Start | ~5s |
| First Token | ~1.5s |
| Average Task (C2) | 30-60s |
| Syntax Verification | +5s |
| Token Cost | ~$0.50-2.00 per task |
| Output Quality | ⭐⭐⭐⭐⭐ |

---

## Cost Optimization

### Use Free CLIs for C1-C2
```
- opencode for trivial tasks
- qwen for simple tasks
- Save codex for C3+
```

### Batch Changes
```
Instead of multiple small tasks:
codex exec "Add feature X"

Better:
codex exec "Add features X, Y, Z with tests"
```

---

## Related Workflows

- `cli-opencode` — Free alternative for C1-C3
- `cli-qwen` — Free alternative with best type hints
- `kilo-mode-code` — Mode-based execution
