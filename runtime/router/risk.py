from .base import BaseRouter, RoutingDecision

class RiskRouter(BaseRouter):
    def route(self, task_prompt: str) -> RoutingDecision:
        return RoutingDecision(
            router_id="risk_router",
            selected_value="default_risk",
            confidence=0.8,
            evidence="Pattern match fallback"
        )
