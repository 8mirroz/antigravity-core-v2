---
name: mcp-builder
description: "Builds, debugs, and optimizes Model Context Protocol (MCP) servers. Use this skill when the user wants to create new MCP tools, resources, or prompts, or when they need to connect an external API to their AI workflow. Helps with architecture design, protocol compliance, environment configuration, and server implementation in TypeScript/Node.js or Python. Emphasizes security, efficient data handling, and clear schema definitions for tool inputs and outputs."
triggers: [mcp, mcp server, protocol, tool schema, resource, context protocol, mcp inspector]
---

# MCP Builder

This skill helps you build, debug, and optimize Model Context Protocol (MCP) servers.

## Core Concepts

-   **Tools**: Executable functions that the AI can call (e.g., `calculate_sigma`, `get_weather`).
-   **Resources**: Data sources that the AI can read (e.g., `file:///logs/error.log`, `db://customer/123`).
-   **Prompts**: Templates for AI interactions (e.g., `code-review-helper`).
-   **Protocol Compliance**: Adhering to the JSON-RPC 2.0 based MCP specification.

## Implementation Workflow

1.  **Design Schema**: Define the inputs and outputs for your tools and resources using JSON Schema.
2.  **Choose Language**: Node.js/TypeScript (recommended) or Python.
3.  **Environment Setup**: Configure `claude_desktop_config.json` correctly.
4.  **Implement Server**: Use the official MCP SDKs.
5.  **Security Review**: Ensure the server only accesses permitted resources and validates all inputs.
6.  **Testing**: Use the `mcp-inspector` tool to verify server behavior.

## Best Practices

-   **Atomic Tools**: Keep tools focused on a single task.
-   **Clear Descriptions**: Provide detailed descriptions for tools and arguments so the AI knows when to use them.
-   **Error Handling**: Return clear, actionable error messages.
-   **Input Validation**: Always validate tool arguments against the schema.
-   **Resource Pagination**: For large datasets, implement pagination for resources.
