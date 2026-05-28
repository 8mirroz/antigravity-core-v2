
from dataclasses import dataclass
from typing import List

@dataclass
class RoleContract:
    role_id: str
    capabilities: List[str]
    forbidden_actions: List[str]
    inputs: List[str]
    outputs: List[str]
    execution_mode: str
