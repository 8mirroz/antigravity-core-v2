# 🌌 OmniRoute Integration — Knowledge Item

## Overview
OmniRoute is an AI gateway providing smart routing, auto-fallbacks, and unified API access. In the Antigravity ecosystem, it serves as a central hub for multi-provider LLM management.

## Installation
- **Binary**: Installed globally via `npm install -g omniroute`.
- **Location**: `/Users/user/.nvm/versions/node/v22.22.2/bin/omniroute`.
- **Configuration**: Managed in `~/.omniroute/.env`.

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
