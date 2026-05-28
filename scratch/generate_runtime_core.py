import os
from pathlib import Path

base_dir = Path("/Users/user/antigravity-core/runtime/core")

def write_py(filename, content):
    path = base_dir / filename
    path.parent.mkdir(parents=True, exist_ok=True)
    with open(path, 'w') as f:
        f.write(content)

write_py("errors.py", """
class AFOSError(Exception):
    pass

class ConfigurationError(AFOSError):
    pass

class ValidationError(AFOSError):
    pass
""")

write_py("task.py", """
from dataclasses import dataclass
from typing import Optional

@dataclass
class Task:
    task_id: str
    prompt: str
    project_type: Optional[str] = None
    complexity: Optional[str] = None
    status: str = "pending"
""")

write_py("project_pack.py", """
from dataclasses import dataclass
from typing import List, Dict

@dataclass
class ProjectPack:
    id: str
    name: str
    version: str
    domain: str
    agents: List[str]
    workflows: List[str]
    quality_gates: List[str]
    memory_policy: Dict
    output_templates: List[str]
""")

write_py("result.py", """
from dataclasses import dataclass
from typing import Any, Dict

@dataclass
class TaskResult:
    task_id: str
    status: str
    outcome: Dict[str, Any]
    trace_id: str
""")

write_py("trace.py", """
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
""")

print("Generated runtime core dataclasses.")
