
from dataclasses import dataclass
from typing import List
from .gate import GateResult

@dataclass
class EvalReport:
    final_status: str
    gate_results: List[GateResult]
