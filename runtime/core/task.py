
from dataclasses import dataclass
from typing import Optional

@dataclass
class Task:
    task_id: str
    prompt: str
    project_type: Optional[str] = None
    complexity: Optional[str] = None
    status: str = "pending"
