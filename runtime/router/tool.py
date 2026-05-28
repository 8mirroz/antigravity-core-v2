from .base import BaseRouter, RoutingDecision

class ToolRouter(BaseRouter):
    def route(self, task_prompt: str) -> RoutingDecision:
        return RoutingDecision(
            router_id="tool_router",
            selected_value="default_tool",
            confidence=0.8,
            evidence="Pattern match fallback"
        )
