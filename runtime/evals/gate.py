
from dataclasses import dataclass

@dataclass
class GateResult:
    gate_id: str
    status: str
    score: float
    block_on_fail: bool
