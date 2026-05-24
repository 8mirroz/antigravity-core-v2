# KI: MCP Schema Validation Error (HTTP 400 Bad Request)

**Date**: 2026-05-13
**Tags**: mcp, error-healing, vertex-ai, schema-validation, proxy

## Context
When interacting with legacy MCP servers (e.g., `mcp-obsidian@1.0.0`), the Agent OS wrapper can crash with an HTTP 400 Bad Request error from Vertex AI:
`tools.X.custom.input_schema.type: Field required`

## Root Cause
Vertex AI and the Claude API enforce strict JSON Schema compliance for tool definitions. They require the `inputSchema` to explicitly define `"type": "object"`. Legacy MCP servers built on older SDKs (like `@modelcontextprotocol/sdk@0.5.0`) often return an empty object `{}` for tools that take no arguments (e.g., `read_notes`, `search_notes`). The Agent OS client blindly forwards this schema, leading to API rejection and trajectory crashes.

## Solution: Schema Normalization Proxy
Instead of forking unmaintained upstream NPM packages, the standard Antigravity pattern is to use a Fast Path proxy wrapper to intercept and sanitize the stdio JSON-RPC traffic on the fly.

### 1. The Normalizer Script
A generic middleware script `scripts/mcp/mcp_schema_normalizer.js` has been created. It wraps any target MCP server command, intercepts `tools/list` responses, and dynamically injects `{"type": "object", "properties": {}}` into any empty `inputSchema`.

### 2. Implementation
To apply this fix to a non-compliant MCP server, update `configs/tooling/mcp_profiles.json` to prefix the server's execution command with the normalizer.

**Before:**
```json
"antigravity-disk": {
  "command": "npx",
  "args": ["-y", "mcp-obsidian"]
}
```

**After:**
```json
"antigravity-disk": {
  "command": "node",
  "args": [
    "${HOME}/antigravity-core/scripts/mcp/mcp_schema_normalizer.js",
    "npx",
    "-y",
    "mcp-obsidian",
    "${VAULT_PATH}"
  ]
}
```

## Future-Proofing
If any other legacy MCP server (e.g., `obsidian-memory-mcp`) exhibits similar schema validation failures, apply the same generic `mcp_schema_normalizer.js` wrapper in their `mcp_profiles.json` definition. This ensures robustness without modifying the host client or upstream packages.
