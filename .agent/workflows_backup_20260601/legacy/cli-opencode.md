# Opencode CLI Workflow

**Status:** ✅ Ready  
**Version:** 1.2.21  
**Best For:** C1-C3 tasks, fast path execution

---

## Overview

Opencode is a terminal-first AI agent with MCP support and free model access. Works out of the box without configuration.

---

## Quick Start

### Basic Execution
```bash
opencode run "<prompt>"
```

### With MCP Servers
```bash
opencode run "<prompt>"
# MCP servers auto-start from .opencode/mcp.json
```

### Headless Server Mode
```bash
opencode serve
# Then attach: opencode attach <url>
```

---

## Agent OS Integration

### Task Routing

| Complexity | Opencode Mode | Command |
|------------|---------------|---------|
| C1 (Trivial) | Direct Run | `opencode run "<prompt>"` |
| C2 (Simple) | Direct Run | `opencode run "<prompt>"` |
| C3 (Medium) | With Context | `opencode run "<prompt>"` (includes repo context) |

### Workflow Steps

#### C1-C2 Fast Path
```
1. Receive task
2. Execute: opencode run "<prompt>"
3. Verify output exists
4. Mark complete
```

#### C3 Quality Path
```
1. Receive task
2. Run: opencode run "<prompt>"
3. Run: opencode run "Review changes for quality"
4. If issues: opencode run "Fix: <issue>"
5. Mark complete
```

---

## MCP Integration

Opencode supports MCP servers for extended capabilities:

```bash
# List MCP servers
opencode mcp list

# Add MCP server
opencode mcp add filesystem --args "/path/to/watch"

# Remove MCP server
opencode mcp remove filesystem
```

### Default MCP Servers
- `filesystem` — File system access
- `memory` — Agent memory store
- `context7` — Context management

---

## Model Configuration

### Default Model
- `minimax-m2.5-free` — Free tier, good for C1-C3

### Change Model
```bash
# Via environment
export OPENCODE_MODEL=google/gemini-2.0-flash-exp:free

# Via config file ~/.opencode/config.json
{
  "model": "qwen/qwen-2.5-coder-32b-instruct:free"
}
```

---

## Examples

### Create a File
```bash
opencode run "Create a Python function to calculate Fibonacci numbers with type hints"
```

### Modify Existing Code
```bash
opencode run "Refactor the factorial function to use recursion instead of iteration"
```

### Code Review
```bash
opencode run "Review all Python files for type safety and add missing type hints"
```

### Debug Error
```bash
opencode run "Fix the TypeError in factorial.py - it should handle float inputs"
```

---

## Best Practices

1. **Keep Prompts Specific**
   - Include file names
   - Specify expected output format
   - Mention constraints upfront

2. **Use MCP for Context**
   - Enable filesystem MCP for file operations
   - Use memory MCP for multi-turn tasks

3. **Verify Output**
   - Always check generated code
   - Run syntax validation for Python
   - Test critical paths

---

## Troubleshooting

### Error: Model not available
```
Solution: Switch to free model
export OPENCODE_MODEL=minimax-m2.5-free
```

### Error: MCP server failed
```
Solution: Check MCP config
opencode mcp list
opencode mcp remove <failing-server>
```

### Slow Response
```
Solution: Use lighter model
export OPENCODE_MODEL=google/gemma-3-4b-it:free
```

---

## Integration with Agent OS

### swarmctl.py Integration
```python
# repos/packages/agent-os/scripts/swarmctl.py
def run_opencode(prompt, model=None):
    cmd = ["opencode", "run", prompt]
    if model:
        cmd.extend(["--model", model])
    return subprocess.run(cmd, capture_output=True, text=True)
```

### Workflow Registration
```yaml
# .agent/workflows/opencode-run.yaml
name: opencode-fast-path
cli: opencode
command: run
approval_mode: auto
tier_support: [C1, C2, C3]
```

---

## Performance Benchmarks

| Metric | Value |
|--------|-------|
| Cold Start | ~2s |
| First Token | ~500ms |
| Average Task (C2) | 15-30s |
| Token Cost | Free |

---

## Related Workflows

- `qwen-run` — Alternative free CLI
- `codex-exec` — Premium option with syntax verification
- `kilo-mode-code` — Mode-based execution
