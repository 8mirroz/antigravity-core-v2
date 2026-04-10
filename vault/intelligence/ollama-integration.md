---
created: 2026-04-08
type: ollama-integration
source: zera-self-evolution
tags: [ollama, local, fallback, models]

# Ollama Local Integration — Zera Fallback

## Status
- ✅ Ollama installed: /opt/homebrew/bin/ollama
- ✅ Ollama running: 2 processes
- ✅ 17 local models available (64.7 GB total)
- ✅ M1 Metal acceleration active
- ✅ HTTP API responding at localhost:11434
- ✅ NanoClaw already configured with Ollama

## API Endpoint
- Base URL: http://localhost:11434
- Generate: POST /api/generate
- Chat: POST /api/chat
- Embeddings: POST /api/embeddings
- Tags: GET /api/tags

## Model Roles
| Role | Model | Size | When to Use |
|------|-------|------|-------------|
| Primary | qwen3-main:8b | 5.2 GB | General reasoning, chat |
| Router | qwen3-router:1.7b | 1.4 GB | Task classification |
| Worker | qwen3-worker:4b | 2.5 GB | Simple tasks |
| Code | deepseek-r1:7b | 4.7 GB | Code analysis |
| Review | deepseek-r1-reviewer:7b | 4.7 GB | Code review |
| Vision | minicpm-v:latest | 5.5 GB | Image analysis |
| Latest | qwen3.5:9b-q4_K_M | 6.6 GB | Best quality local |
| Advanced | gemma4:e2b | 7.2 GB | Complex reasoning |
| Backup | gemma3:4b | 3.3 GB | Simple fallback |

## Full Model List
- minicpm-v:latest (5 GB)
- qwen3.5:9b-q4_K_M (6 GB)
- gemma4:e2b (6 GB)
- llama3.1:8b (4 GB)
- qwen3-worker:4b (2 GB)
- qwen3-main:8b (5 GB)
- qwen3-router:1.7b (1 GB)
- deepseek-r1-reviewer:7b (4 GB)
- deepseek-r1:7b (4 GB)
- gemma3:4b (3 GB)
- qwen3:8b (5 GB)
- qwen3:4b (2 GB)
- llama3.1:latest (4 GB)
- mistral:7b (4 GB)
- qwen3:1.7b (1 GB)
- qwen2.5-coder:7b (4 GB)
- qwen3:latest (5 GB)

## Integration with Zera
1. Zera uses OpenRouter API as primary (qwen/qwen3-235b-a22b)
2. On API failure (401, timeout, network) → check Ollama availability
3. If Ollama running → switch to local model
4. Inform Artem: "Switched to local model [name]"
5. When API recovers → switch back automatically

## NanoClaw Integration
NanoClaw already uses Ollama for:
- Local fallback when OpenRouter quota exceeded
- Offline operation
- Cost-free tasks
- Privacy-sensitive operations

## Quick Commands
```bash
ollama list                              # List models
ollama run qwen3-main:8b "question"      # Quick query
curl http://localhost:11434/api/tags     # API check
curl http://localhost:11434/api/generate -d '{"model":"qwen3-main:8b","prompt":"Hi","stream":false}'
```
