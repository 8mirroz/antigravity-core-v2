# Bonsai CLI Workflow

**Status:** ✅ Ready (auth required)  
**Version:** 0.4.4  
**Best For:** C1-C2 tasks, simple quick tasks

---

## Overview

Bonsai CLI is a wrapper around **Claude Code** with Bonsai authentication layer. Uses Claude models via Claude Code backend.

---

## Installation

```bash
# Install or update
npm install -g @bonsai-ai/cli@latest

# Or with custom prefix if permissions issue
npm install -g @bonsai-ai/cli@latest --prefix ~/.npm-global
```

---

## Setup

### 1. Login (Required)
```bash
bonsai login
# Opens browser, enter code shown in terminal
# Code expires in 5 minutes
```

### 2. Verify
```bash
bonsai --version
# Should show 0.4.4 or later
```

---

## Quick Start

### Basic Execution (stdin mode)
```bash
echo "<prompt>" | bonsai start --print
```

### Interactive Mode
```bash
bonsai start
```

### With Working Directory
```bash
cd /path/to/project
echo "<prompt>" | bonsai start --print
```

---

## Agent OS Integration

### Task Routing

| Complexity | Bonsai Mode | Command |
|------------|-------------|---------|
| C1 (Trivial) | Print Mode | `echo "<prompt>" \| bonsai start --print` |
| C2 (Simple) | Print Mode | `echo "<prompt>" \| bonsai start --print` |
| C3+ | Not Recommended | Use qwen/codex |

### Workflow Steps

#### C1-C2 Fast Path
```
1. Receive task
2. Execute: echo "<prompt>" | bonsai start --print
3. Verify output
4. Mark complete
```

---

## Command Reference

### Core Commands
```bash
# Login (first time only)
bonsai login

# Start interactive
bonsai start

# Non-interactive with stdin
echo "<prompt>" | bonsai start --print

# Logout
bonsai logout
```

---

## Examples

### Create a Function
```bash
echo "Create a Python function to calculate factorial" | bonsai start --print
```

### Fix a Bug
```bash
echo "Fix the off-by-one error in line 10 of utils.py" | bonsai start --print
```

### Explain Code
```bash
echo "Explain what this function does: $(cat function.py)" | bonsai start --print
```

---

## Limitations

1. **No Auto-Approve** — Bonsai asks for confirmation before writing files
2. **Stdin Required** — Must use `echo "<prompt>" | bonsai start --print`
3. **Claude Code Backend** — Requires npx to download Claude Code on first run
4. **No Mode System** — Unlike Kilo, no specialized modes

---

## Best Practices

1. **Use for Simple Tasks**
   - C1-C2 only
   - Quick code generation
   - Explanations

2. **Pipe Prompts**
   ```bash
   # Always use echo | bonsai start --print
   echo "task" | bonsai start --print
   ```

3. **Check Output**
   - Review generated code
   - Test before committing

---

## Troubleshooting

### Error: Input must be provided through stdin
```
Problem: Using prompt argument instead of stdin with --print
Solution: echo "<prompt>" | bonsai start --print
```

### Error: Authentication required
```
Solution: Login
bonsai login
```

### Error: Claude Code download failed
```
Solution: Install Claude Code separately
npm install -g @anthropic-ai/claude-code
```

### First Run Slow
```
Normal: Claude Code downloads via npx on first run
Subsequent runs are faster
```

---

## Integration with Agent OS

### swarmctl.py Integration
```python
def run_bonsai(prompt):
    import subprocess
    
    cmd = ['echo', prompt, '|', 'bonsai', 'start', '--print']
    # Or using shell
    result = subprocess.run(
        f'echo "{prompt}" | bonsai start --print',
        shell=True,
        capture_output=True,
        text=True
    )
    return result
```

### Workflow Registration
```yaml
# .agent/workflows/cli-bonsai.yaml
name: bonsai-fast-path
cli: bonsai
command: "echo \"{prompt}\" | bonsai start --print"
requires_auth: true
tier_support: [C1, C2]
```

---

## Performance Benchmarks

| Metric | Value |
|--------|-------|
| Cold Start | ~10s (downloads Claude Code) |
| Warm Start | ~3s |
| First Token | ~1s |
| Average Task (C2) | 20-40s |
| Token Cost | Free (Bonsai quota) |

---

## Comparison

| Feature | Bonsai | Opencode | Qwen |
|---------|--------|----------|------|
| Auth Required | ✅ | ❌ | ❌ |
| Auto-Approve | ❌ | N/A | ✅ (-y) |
| Models | Claude | Free | Qwen |
| Speed | ⭐⭐⭐ | ⭐⭐⭐⭐⭐ | ⭐⭐⭐⭐ |
| Quality | ⭐⭐⭐⭐⭐ | ⭐⭐⭐ | ⭐⭐⭐⭐ |

---

## Related Workflows

- `cli-opencode` — Faster, no auth
- `cli-qwen` — Better type hints, no auth
- `cli-codex` — Premium with syntax verification
