from .base import BaseRouter, RoutingDecision

class ModelRouter(BaseRouter):
    def route(self, task_prompt: str) -> RoutingDecision:
        return RoutingDecision(
            router_id="model_router",
            selected_value="default_model",
            confidence=0.8,
            evidence="Pattern match fallback"
        )
