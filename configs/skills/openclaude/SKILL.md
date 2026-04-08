# openclaude Skill

**Executor:** `openclaude` (github.com/Gitlawb/openclaude)
**Type:** CLI coding agent — 200+ models via OpenAI-compatible API
**Lanes:** `local` (Ollama/$0) · `free` (OpenRouter) · `ci` (GitHub Models)

## Activation

| Condition | Lane |
|-----------|------|
| C1/C2 + Ollama available | `openclaude_local` → $0 cost |
| C1/C2 + no Ollama | `fast` via OpenRouter |
| CI/CD (GitHub Actions) | `openclaude_ci` via GitHub Models |
| C3+ swarm sub-agent | `openclaude_free` via OpenRouter |

## Usage

```bash
# Local (zero cost)
openclaude --model ollama/qwen2.5-coder:7b --no-interactive "fix the bug in src/foo.py"

# Free tier via OpenRouter
openclaude --model openrouter/qwen/qwen3.6-plus-preview:free --no-interactive "implement feature X"

# CI via GitHub Models
openclaude --model github/gpt-4o --no-interactive "review diff HEAD~1"
```

## Integration Points

- `configs/orchestrator/models.yaml` → `AGENT_LANE_OPENCLAUDE_*`
- `configs/tooling/routing-matrix.yaml` → `lane_thresholds.openclaude_local`
- `.github/workflows/` → `openclaude-review.yml` (auto PR review)
- `configs/tooling/mcp_profiles.json` → add `openclaude-executor` to swarm profile

## Cost Profile

| Lane | Model | Cost/1K tokens |
|------|-------|----------------|
| local | ollama/qwen2.5-coder:7b | $0.000 |
| free | qwen3.6-plus-preview:free | $0.000 |
| ci | github/gpt-4o | $0.000 (GitHub quota) |

## Routing Decision Tree

```
task C1/C2?
  └─ ollama running? → openclaude_local ($0)
  └─ no ollama → fast lane (openrouter free)
task C3+ sub-agent?
  └─ openclaude_free (openrouter)
CI/CD context?
  └─ openclaude_ci (github models)
```

## Notes

- openclaude supports `--system-prompt` for injecting role contracts
- Use `--context-file` to pass compressed templates T1-T7
- Supports `--output-format json` for structured agent output parsing
- Compatible with all OpenRouter models in `configs/orchestrator/models.yaml`
