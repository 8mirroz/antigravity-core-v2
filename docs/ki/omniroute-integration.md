# 🌌 OmniRoute Integration — Knowledge Item

## Overview
OmniRoute is an AI gateway providing smart routing, auto-fallbacks, and unified API access. In the Antigravity ecosystem, it serves as a central hub for multi-provider LLM management.

## Installation

- **Node.js**: v20.20.1 or v22.13.1 (v22.22.2 has type-stripping incompatibility)
- **Binary**: Installed globally via `npm install -g omniroute`.
- **MCP Server**: Use `bin/mcp-server.mjs` directly (NOT CLI)
- **Configuration**: Managed in `~/.omniroute/.env`.

## Working Configuration

Use mcp-server.mjs directly to avoid TypeScript CLI issues:

```json
{
  "omniroute": {
    "command": "/Users/user/.nvm/versions/node/v20.20.1/bin/node",
    "args": ["/Users/user/.nvm/versions/node/v22.22.2/lib/node_modules/omniroute/bin/mcp-server.mjs"],
    "env": {
      "PATH": "/Users/user/.nvm/versions/node/v20.20.1/bin:/usr/bin:/bin:/usr/sbin:/sbin",
      "OMNIROUTE_CONFIG_DIR": "/Users/user/.omniroute"
    }
  }
}
```

## Known Issues

- **v22.22.2 CLI fails**: `ERR_UNSUPPORTED_NODE_MODULES_TYPE_STRIPPING` — use v22.13.1 or mcp-server.mjs directly
- **Full server hangs**: HTTP requests hang forever — use MCP mode (`omniroute --mcp`)

## Features
- **Smart Routing**: Pool multiple providers (OpenRouter, Anthropic, Gemini, etc.).
- **Auto Fallback**: Automatically switches to healthy providers on failure.
- **MCP Support**: Exposes management tools via Model Context Protocol.
- **Stealth Mode**: CLI fingerprint compatibility for official tools.

## MCP Usage
Registered as an MCP server at `configs/tooling/mcpServers/omniroute.json`.
Available tools:
- `omniroute_get_health`: Current system and provider status.
- `omniroute_list_combos`: List configured model combinations.
- `omniroute_check_quota`: Check remaining token/request budget.
- `omniroute_route_request`: Manually test routing (advanced).

## Configuration Management
The `~/.omniroute/.env` is initialized with keys from the local `antigravity-core/.env`. 
To update keys, modify `~/.omniroute/.env` and restart the OmniRoute server (if running).

## Troubleshooting
- Check logs: `~/.omniroute/logs/application/app.log` (if enabled).
- Health check: Run `omniroute --version` to verify binary availability.
- Port conflict: Default is `20128`. Change via `PORT` in `.env`.
