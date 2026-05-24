from __future__ import annotations

import logging
from typing import Any, Dict, List

logger = logging.getLogger(__name__)

class McpNormalizer:
    """
    Defensive layer for normalizing MCP tool schemas.
    Ensures compatibility with strict LLM providers (Vertex AI, Anthropic).
    """

    @staticmethod
    def normalize_tool_definition(tool_def: Dict[str, Any]) -> Dict[str, Any]:
        """
        Sanitizes a single tool definition.
        
        Args:
            tool_def: Raw tool definition from an MCP server.
            
        Returns:
            A normalized tool definition.
        """
        name = tool_def.get("name", "unknown_tool")
        
        # Ensure inputSchema exists
        if "inputSchema" not in tool_def:
            logger.warning("Tool '%s' missing inputSchema. Injecting empty object schema.", name)
            tool_def["inputSchema"] = {
                "type": "object",
                "properties": {}
            }
            return tool_def

        schema = tool_def["inputSchema"]
        
        # ROOT CAUSE FIX: Ensure type is "object"
        if schema.get("type") != "object":
            logger.info("Normalizing inputSchema type for tool '%s' to 'object'.", name)
            schema["type"] = "object"

        # Ensure properties is a dict
        if "properties" not in schema or not isinstance(schema["properties"], dict):
            logger.debug("Tool '%s' missing or invalid properties. Normalizing to empty dict.", name)
            schema["properties"] = {}

        # Ensure required is a list of strings
        if "required" in schema:
            if not isinstance(schema["required"], list):
                logger.warning("Tool '%s' has non-list 'required' field. Removing.", name)
                del schema["required"]
            else:
                # Filter out non-existent properties from required list
                valid_props = schema["properties"].keys()
                sanitized_required = [r for r in schema["required"] if isinstance(r, str) and r in valid_props]
                if len(sanitized_required) != len(schema["required"]):
                    logger.info("Sanitized 'required' fields for tool '%s'.", name)
                schema["required"] = sanitized_required

        return tool_def

    @classmethod
    def normalize_tools_list(cls, tools: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """Normalizes a list of tool definitions."""
        return [cls.normalize_tool_definition(t) for t in tools]
