
from dataclasses import dataclass
from typing import Any, Dict

@dataclass
class TaskResult:
    task_id: str
    status: str
    outcome: Dict[str, Any]
    trace_id: str
