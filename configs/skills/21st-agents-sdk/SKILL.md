---
name: 21st-agents-sdk
description: Reference guide for using 21st Agents SDK/CLI to scaffold, deploy, and operate an agent (including token route + MCP attachment patterns).
---

# 21st Agents SDK / CLI

## When to use
- Нужно “упаковать” агента в управляемый рантайм (sandbox + observability + UI) на 21st.
- Нужно быстро поднять демо “design agent” для команды (без собственной инфраструктуры).

## Keys / auth
- CLI хранит креды в `~/.an/credentials`.
- Для non-interactive сценариев используйте `API_KEY_21ST` (не коммитить; хранить в env/secret manager).

## Canonical commands
```bash
# Auth (interactive)
npx @21st-sdk/cli login

# Auth (non-interactive)
API_KEY_21ST=an_sk_... npx @21st-sdk/cli login --api-key $API_KEY_21ST

# Scaffold (optional)
npx @21st-sdk/cli init --name my-agent

# Deploy all agents under ./agents
npx @21st-sdk/cli deploy

# Deploy one agent only
npx @21st-sdk/cli deploy --agent my-agent

# Env management
npx @21st-sdk/cli env list my-agent
npx @21st-sdk/cli env set my-agent OPENAI_API_KEY sk-...
npx @21st-sdk/cli env remove my-agent OPENAI_API_KEY

# Logs
npx @21st-sdk/cli logs my-agent --json
```

## Project layout (21st)
`agents/<slug>/index.ts` (или `index.js`) — entrypoint.

## Third-party MCP servers in 21st
При деплое 21st подхватывает sibling файл `agents/<slug>/.mcp.json` (рядом с `index.ts`).
- Не хардкодить секреты — использовать placeholders `${VAR}` и задавать через dashboard/CLI env vars.
- Формат `.mcp.json` совместим с Claude Code MCP config.

Минимальный шаблон:
```json
{
  "mcpServers": {
    "example": {
      "command": "npx",
      "args": ["-y", "@example/mcp@latest"],
      "env": { "API_KEY": "${EXAMPLE_API_KEY}" }
    }
  }
}
```

## Next.js token route (reference)
21st SDK рекомендует делать server-side token exchange, чтобы секретный ключ не попадал в браузер.
Смотри “Get Started” в официальных docs 21st (createTokenHandler).

