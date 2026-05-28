from .base import BaseRouter, RoutingDecision

class ComplexityRouter(BaseRouter):
    def route(self, task_prompt: str) -> RoutingDecision:
        return RoutingDecision(
            router_id="complexity_router",
            selected_value="default_complexity",
            confidence=0.8,
            evidence="Pattern match fallback"
        )
