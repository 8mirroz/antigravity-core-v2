# Qwen CLI Workflow

**Status:** ✅ Ready  
**Version:** 0.12.0  
**Best For:** C1-C4 tasks, comprehensive error handling, type-safe code

---

## Overview

Qwen Code CLI is Alibaba's official terminal AI agent with excellent type hint support and comprehensive documentation generation.

---

## Installation

```bash
# Official installation script
curl -fsSL https://qwen-code-assets.oss-cn-hangzhou.aliyuncs.com/installation/install-qwen.sh | bash

# Verify installation
qwen --version
```

---

## Quick Start

### Basic Execution (YOLO Mode)
```bash
qwen -y "<prompt>"
```

### Interactive Mode
```bash
qwen -i "<prompt>"
```

### With Specific Model
```bash
qwen -m qwen-2.5-coder "<prompt>"
```

### Resume Last Session
```bash
qwen -c
```

---

## Agent OS Integration

### Task Routing

| Complexity | Qwen Mode | Command |
|------------|-----------|---------|
| C1 (Trivial) | YOLO Direct | `qwen -y "<prompt>"` |
| C2 (Simple) | YOLO Direct | `qwen -y "<prompt>"` |
| C3 (Medium) | Interactive | `qwen -i "<prompt>"` |
| C4 (Complex) | Interactive + Review | `qwen -i "<prompt>"` then review |

### Workflow Steps

#### C1-C2 Fast Path
```
1. Receive task
2. Execute: qwen -y "<prompt>"
3. Verify output exists
4. Mark complete
```

#### C3 Quality Path
```
1. Receive task
2. Execute: qwen -i "<prompt>"
3. Review generated code
4. If issues: qwen -i "Fix: <issue>"
5. Mark complete
```

#### C4 Complex Path
```
1. Receive task
2. Execute: qwen -i "Plan: <task>"
3. Review plan
4. Execute: qwen -i "Implement: <approved plan>"
5. Run: qwen -i "Self-review the implementation"
6. Mark complete
```

---

## Command Reference

### Core Commands
```bash
# Run with auto-approve
qwen -y "<prompt>"

# Run interactive (ask for approval)
qwen -i "<prompt>"

# Run with specific model
qwen -m <model> "<prompt>"

# Resume last session
qwen -c

# Debug mode
qwen -d "<prompt>"
```

### MCP Management
```bash
# List MCP servers
qwen mcp list

# Add MCP server
qwen mcp add <name> --config <config.json>
```

### Extensions
```bash
# List extensions
qwen extensions list

# Enable extension
qwen extensions enable <name>
```

---

## Model Configuration

### Available Models
| Model | Use Case | Tier |
|-------|----------|------|
| `qwen-2.5-coder` | Code generation | Free |
| `qwen-2.5-72b-instruct` | Complex reasoning | Free |
| `qwen3-4b:free` | Fast responses | Free |
| `qwen3-coder:free` | Advanced coding | Free |

### Set Default Model
```bash
# Via environment
export QWEN_MODEL=qwen-2.5-coder

# Via settings.json (~/.qwen/settings.json)
{
  "model": {
    "default": "qwen-2.5-coder"
  }
}
```

---

## Examples

### Create Type-Safe Code
```bash
qwen -y "Create a Python function to calculate Fibonacci with type hints and docstring"
```

### Refactor with Error Handling
```bash
qwen -y "Add comprehensive error handling to factorial.py including TypeError and ValueError"
```

### Generate Documentation
```bash
qwen -y "Add Google-style docstrings to all functions in utils.py"
```

### Code Review
```bash
qwen -i "Review src/ for type safety issues and suggest fixes"
```

---

## Best Practices

1. **Use -y for Simple Tasks**
   - C1-C2 tasks work well with YOLO mode
   - Faster execution, no approval prompts

2. **Use -i for Complex Tasks**
   - C3+ tasks benefit from interactive approval
   - Review changes before applying

3. **Leverage Type Hints**
   - Qwen excels at generating comprehensive type annotations
   - Request `isinstance` checks for runtime validation

4. **Request Examples**
   - Qwen includes usage examples in docstrings
   - Add "with examples" to prompt

---

## Troubleshooting

### Error: Unknown argument
```
Problem: Using --yes instead of -y
Solution: qwen -y "<prompt>"
```

### Error: Model not found
```
Solution: Use available free model
qwen -m qwen-2.5-coder "<prompt>"
```

### Session Resume Failed
```
Solution: Check chat recording enabled
qwen --chat-recording true
```

---

## Integration with Agent OS

### swarmctl.py Integration
```python
def run_qwen(prompt, yolo=False, model=None):
    cmd = ["qwen"]
    if yolo:
        cmd.append("-y")
    if model:
        cmd.extend(["-m", model])
    cmd.append(prompt)
    return subprocess.run(cmd, capture_output=True, text=True)
```

### Workflow Registration
```yaml
# .agent/workflows/qwen-run.yaml
name: qwen-fast-path
cli: qwen
command: run
yolo_flag: "-y"
approval_mode: auto
tier_support: [C1, C2, C3, C4]
```

---

## Performance Benchmarks

| Metric | Value |
|--------|-------|
| Cold Start | ~3s |
| First Token | ~800ms |
| Average Task (C2) | 20-40s |
| Token Cost | Free (DashScope quota) |
| Output Quality | ⭐⭐⭐⭐⭐ (Best in class) |

---

## Comparison with Other CLIs

| Feature | Qwen | Opencode | Codex |
|---------|------|----------|-------|
| Type Hints | ⭐⭐⭐⭐⭐ | ⭐⭐⭐⭐ | ⭐⭐⭐⭐ |
| Error Handling | ⭐⭐⭐⭐⭐ | ⭐⭐⭐ | ⭐⭐⭐⭐ |
| Examples | ⭐⭐⭐⭐⭐ | ⭐⭐ | ⭐⭐⭐ |
| Speed | ⭐⭐⭐⭐ | ⭐⭐⭐⭐⭐ | ⭐⭐⭐ |
| Free Tier | ✅ | ✅ | ❌ |

---

## Related Workflows

- `cli-opencode` — Faster alternative, simpler tasks
- `codex-exec` — Premium with syntax verification
- `kilo-mode-code` — Mode-based execution
