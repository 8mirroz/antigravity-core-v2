from .base import BaseRouter, RoutingDecision

class DomainRouter(BaseRouter):
    def route(self, task_prompt: str) -> RoutingDecision:
        return RoutingDecision(
            router_id="domain_router",
            selected_value="default_domain",
            confidence=0.8,
            evidence="Pattern match fallback"
        )
