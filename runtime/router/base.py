from dataclasses import dataclass
from typing import List, Optional

@dataclass
class RoutingDecision:
    router_id: str
    selected_value: str
    confidence: float
    evidence: str
    fallback_used: bool = False
    warnings: List[str] = None

class BaseRouter:
    def route(self, task_prompt: str) -> RoutingDecision:
        raise NotImplementedError
