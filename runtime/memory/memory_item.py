
from dataclasses import dataclass
from typing import List

@dataclass
class MemoryItem:
    id: str
    type: str
    scope: str
    project_id: str
    content: str
    status: str = "raw"
