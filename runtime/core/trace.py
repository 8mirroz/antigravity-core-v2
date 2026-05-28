
from dataclasses import dataclass, field
from typing import List, Dict, Any
import datetime

@dataclass
class Trace:
    task_id: str
    timestamp: str = field(default_factory=lambda: datetime.datetime.now().isoformat())
    user_input_hash: str = ""
    project_type: str = ""
    complexity: str = ""
    domain: str = ""
    risk: str = ""
    selected_agents: List[str] = field(default_factory=list)
    selected_models: List[str] = field(default_factory=list)
    selected_tools: List[str] = field(default_factory=list)
    execution_mode: str = ""
    workflow_id: str = ""
    quality_gates: List[str] = field(default_factory=list)
    files_read: List[str] = field(default_factory=list)
    files_written: List[str] = field(default_factory=list)
    tests_run: List[str] = field(default_factory=list)
    evals_run: List[str] = field(default_factory=list)
    warnings: List[str] = field(default_factory=list)
    errors: List[str] = field(default_factory=list)
    final_status: str = "unknown"
    lessons_learned: List[str] = field(default_factory=list)
    memory_candidates: List[str] = field(default_factory=list)
