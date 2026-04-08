# Zera × CLI Tools — Configuration & Status

## ⚠️ Critical Issue: OpenRouter API Key Invalid

```
Key:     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
Error:   HTTP 401 User not found
Status:  EXPIRED / REVOKED / INVALID
```

All tools that depend on this key will fail. Need a new key from:
https://openrouter.ai/settings/keys

---

## Available CLI Tools

| Tool | Version | Status | Auth | Best For |
|------|---------|--------|------|----------|
| **qwen** | 0.14.1 | ⚠️ Needs auth | `qwen auth qwen-oauth` (free) | Primary model for Zera |
| **opencode** | 1.3.3 | ✅ Ready | Built-in / free | Fast tasks |
| **cline** | 2.9.0 | ⚠️ Needs config | config.json | Plan/act mode |
| **hermes** | 0.7.0 | ⚠️ Invalid key | OpenRouter | Zera runtime |
| codex | — | ❌ Not installed | — | — |
| kilo | — | ❌ Not installed | — | — |
| kiro | — | ❌ Not installed | — | — |

---

## How to Fix — 3 Options

### Option 1: Qwen OAuth (FREE, no key needed)
```bash
qwen auth qwen-oauth
# Opens browser → login → done
```
After OAuth, Qwen CLI works with free tier automatically.

### Option 2: New OpenRouter Key
```bash
# 1. Get new key: https://openrouter.ai/settings/keys
# 2. Update all configs:
export OPENROUTER_API_KEY="sk-or-v1-NEW_KEY_HERE"

# 3. Update .env files
echo "OPENROUTER_API_KEY=sk-or-v1-NEW_KEY_HERE" > ~/.hermes/.env
echo "OPENROUTER_API_KEY=sk-or-v1-NEW_KEY_HERE" >> ~/.hermes/profiles/antigravity/.env
echo "OPENROUTER_API_KEY=sk-or-v1-NEW_KEY_HERE" >> ~/.hermes/profiles/zera/.env
```

### Option 3: Use opencode as Zera's model temporarily
opencode has built-in free models, no key required.

---

## Qwen CLI Configuration

### Current Settings (~/.qwen/settings.json)
```json
{
  "model": "qwen/qwen3-coder",
  "theme": "Qwen Default",
  "chatRecording": true,
  "mcp": { "enabled": true },
  "telemetry": { "enabled": false }
}
```

### ⚠️ Model Name Issue
`qwen/qwen3-coder` does NOT exist on OpenRouter.

**Available Qwen models on OpenRouter:**
| Model | Free | Context |
|-------|------|---------|
| `qwen/qwen3-235b-a22b` | Check | Large |
| `qwen/qwen3-30b-a3b` | Check | Medium |
| `qwen/qwen3-14b` | Check | Small |
| `qwen/qwen-plus` | Check | Large |
| `qwen/qwen-turbo` | ✅ Free | Fast |

**Recommended for Zera:** `qwen/qwen3-235b-a22b` (best quality) or `qwen/qwen-turbo` (fastest)

### MCP Servers Configured
```json
{
  "filesystem": {
    "command": "npx",
    "args": ["-y", "@modelcontextprotocol/server-filesystem",
             "/Users/user/antigravity-core-v5-refactor",
             "/Users/user/antigravity-vault"]
  }
}
```

---

## Quick Commands for Zera

```bash
# After fixing auth:
qwen auth qwen-oauth            # Free auth
qwen -p "Привет, я Zera"        # Quick test
qwen -i                          # Interactive mode
qwen -m qwen/qwen3-235b-a22b -p "test"  # Specific model

# opencode (works now):
opencode run "Hello"             # Quick query

# cline:
cline -y "Hello"                 # YOLO mode

# hermes (after new key):
zera chat                        # Zera interactive
zera chat -q "Привет"            # Zera quick question
```

---

## Files Modified

| File | Purpose |
|------|---------|
| `~/.qwen/settings.json` | Qwen CLI config + MCP |
| `~/.hermes/profiles/zera/config.yaml` | Zera profile (model: qwen3-coder) |
| `~/.hermes/profiles/zera/.env` | VAULT_PATH set |
| `~/.hermes/profiles/antigravity/.env` | Created with keys |
| `Zera/HERMES_SOUL.md` | Zera persona for Hermes |

---

*Created: 2026-04-08*
*Status: API key invalid — needs replacement before tools work*
