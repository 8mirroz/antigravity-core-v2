from .base import BaseRouter, RoutingDecision

class ExecutionRouter(BaseRouter):
    def route(self, task_prompt: str) -> RoutingDecision:
        return RoutingDecision(
            router_id="execution_router",
            selected_value="default_execution",
            confidence=0.8,
            evidence="Pattern match fallback"
        )
