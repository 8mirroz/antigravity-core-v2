# Exploration Report: Trajectory HTTP 400 Bad Request (tools.6.custom.input_schema.type)

**Date**: 2026-05-13
**Explorer**: AI Explorer

---

## 1. Problem & Scope

**Core Question**: Why is the Agent OS / LLM client throwing an HTTP 400 Bad Request (`tools.6.custom.input_schema.type: Field required`) when making a request to Vertex AI, and how do we resolve it permanently?

**Exploration Scope**:
- Included: MCP Server definitions (`mcp_profiles.json`), Vertex AI API constraints, `mcp-obsidian` package analysis.
- Excluded: General API authentication issues.

---

## 2. Key Insights

> [3-5 most important findings, 1-2 sentences each]

1. **Vertex AI Tool Schema Strictness**: Vertex AI (and Claude API under Vertex) strictly requires every tool to have a valid JSON schema with `"type": "object"` in `input_schema` (or `parameters`). Empty schemas `{}` are rejected with a 400 error.
2. **Root Cause in `mcp-obsidian`**: The `antigravity-disk` MCP server is powered by the `mcp-obsidian@1.0.0` NPM package, which was published a year ago using an outdated `@modelcontextprotocol/sdk` (0.5.0). It returns `{}` for the `inputSchema` of tools that have no arguments (like `read_notes` and `search_notes`).
3. **Client-Side Vulnerability**: The host client (Agent OS wrapper) blindly forwards the MCP server's `inputSchema` to the LLM provider without validation or normalization, leading to catastrophic trajectory failures when a non-compliant schema is introduced.

---

## 3. Detailed Findings

### 3.1 Sub-problem 1: Which tool is causing the error?
**Exploration Method**: 🔍 Search
**Findings**:
- The error indicates the 7th tool (`tools.6`).
- Examining the available tools for `antigravity-disk`, the `mcp_antigravity-disk_read_notes` and `mcp_antigravity-disk_search_notes` tools have NO properties defined. Their parameters map to an empty object `{}`.

### 3.2 Sub-problem 2: Why is the tool's schema missing `type`?
**Exploration Method**: 🔍 Search
**Findings**:
- Grepping for `antigravity-disk` reveals it maps to `npx -y mcp-obsidian` in `configs/tooling/mcp_profiles.json`.
- `npm info mcp-obsidian` shows it is an external package `mcp-obsidian@1.0.0` published over a year ago. It uses legacy zod-to-json-schema mapping which translates `z.object({})` to an empty `{}` instead of `{"type": "object", "properties": {}}`.

### 3.3 Sub-problem 3: How can it be solved?
**Exploration Method**: 🧠 Diverge
**Findings**:
- **Option A**: Fork `mcp-obsidian` locally into `repos/mcp/obsidian` and fix the Zod schema declaration.
- **Option B**: Add a normalization layer in the Agent OS MCP client to inject `{"type": "object", "properties": {}}` if `inputSchema` is missing or empty.
- **Option C**: Create a proxy MCP server that wraps `mcp-obsidian` and patches the schema on the fly.

---

## 4. Ideas/Solutions List (If applicable)

| Solution | Novelty | Feasibility | Impact | Recommendation |
|----------|:-------:|:-----------:|:------:|:--------------:|
| **Fork `mcp-obsidian` Locally** | ★☆☆ | ★★★ | ★★☆ | ⭕ |
| **Agent OS Normalization Middleware** | ★★☆ | ★★★ | ★★★ | ⭐ |
| **MCP Proxy Wrapper** | ★★★ | ★★☆ | ★★☆ | ⭕ |

---

## 5. Action Recommendations

| Priority | Recommendation | Reason |
|:--------:|----------------|--------|
| P0 | **Implement Schema Normalization in Agent OS Client** | Prevents any legacy or buggy MCP server from crashing the entire trajectory by sanitizing schemas *before* they hit the Vertex AI API. |
| P1 | **Create a local fork of `mcp-obsidian`** | Ensures `antigravity-disk` returns fully compliant JSON Schema natively. Update `configs/tooling/mcp_profiles.json` to point to the local fork. |

---

## 6. Limitations & To-Explore

- Need to verify exactly which file in the `antigravity-core` repo handles the LLM API requests to inject the normalization patch (e.g. inside `repos/packages/agent-os/`).
- Need to check if any other MCP servers are using outdated SDKs that might exhibit the same behavior.

---

## 7. References

1. `configs/tooling/mcp_profiles.json` (Profile registry)
2. NPM registry data for `mcp-obsidian@1.0.0`
