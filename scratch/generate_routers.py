import os
from pathlib import Path

base_dir = Path("/Users/user/antigravity-core/runtime/router")

def write_py(filename, content):
    path = base_dir / filename
    path.parent.mkdir(parents=True, exist_ok=True)
    with open(path, 'w') as f:
        f.write(content)

base_router = """from dataclasses import dataclass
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
"""

write_py("base.py", base_router)

routers = ["complexity", "domain", "risk", "model", "tool", "execution"]

for r in routers:
    write_py(f"{r}.py", f"""from .base import BaseRouter, RoutingDecision

class {r.capitalize()}Router(BaseRouter):
    def route(self, task_prompt: str) -> RoutingDecision:
        return RoutingDecision(
            router_id="{r}_router",
            selected_value="default_{r}",
            confidence=0.8,
            evidence="Pattern match fallback"
        )
""")

print("Generated routers.")
