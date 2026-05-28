import os
from pathlib import Path

def write_py(path_str, content):
    path = Path(path_str)
    path.parent.mkdir(parents=True, exist_ok=True)
    with open(path, 'w') as f:
        f.write(content)

base = "/Users/user/antigravity-core/"

# Step 8: role resolver
write_py(base + "runtime/agents/role_contract.py", """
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
""")

write_py(base + "runtime/agents/role_resolver.py", """
from typing import List, Dict

class RoleAssignmentPlan:
    def __init__(self, primary_role: str, supporting_roles: List[str], council: str = None):
        self.primary_role = primary_role
        self.supporting_roles = supporting_roles
        self.council = council

class RoleResolver:
    def __init__(self, roles_dir: str):
        self.roles_dir = roles_dir
        
    def resolve(self, domain: str, complexity: str) -> RoleAssignmentPlan:
        if complexity in ["C4", "C5"]:
            return RoleAssignmentPlan(primary_role="architect", supporting_roles=["engineer", "reviewer"], council="c4_c5_council")
        return RoleAssignmentPlan(primary_role="engineer", supporting_roles=["reviewer"])
""")

# Step 9: lifecycle skeleton
lifecycles = ["intake", "route", "context", "plan", "execute", "validate", "deliver", "learn"]
for lc in lifecycles:
    write_py(base + f"runtime/lifecycle/{lc}.py", f"""
class {lc.capitalize()}Phase:
    def run(self, *args, **kwargs):
        print("Running {lc} phase")
        return {{"status": "success", "phase": "{lc}"}}
""")

write_py(base + "runtime/lifecycle/pipeline.py", """
from .intake import IntakePhase
from .route import RoutePhase
from .context import ContextPhase
from .plan import PlanPhase
from .execute import ExecutePhase
from .validate import ValidatePhase
from .deliver import DeliverPhase
from .learn import LearnPhase

def run_task(user_input: str, project_type: str = None):
    IntakePhase().run(user_input)
    RoutePhase().run()
    ContextPhase().run()
    PlanPhase().run()
    ExecutePhase().run()
    ValidatePhase().run()
    DeliverPhase().run()
    LearnPhase().run()
    return {"status": "completed"}
""")

# Step 10: trace schema script
write_py(base + "scripts/trace_to_memory.py", """
import sys

def main():
    print("Trace to memory candidate converter stub")
    
if __name__ == "__main__":
    main()
""")

# Step 11: memory governance
write_py(base + "runtime/memory/memory_item.py", """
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
""")

write_py(base + "runtime/memory/memory_store.py", "class MemoryStore:\n    pass\n")
write_py(base + "runtime/memory/promotion.py", "class MemoryPromoter:\n    pass\n")
write_py(base + "runtime/memory/retrieval.py", "class MemoryRetriever:\n    pass\n")

# Step 12: evals / quality gate runner
write_py(base + "runtime/evals/gate.py", """
from dataclasses import dataclass

@dataclass
class GateResult:
    gate_id: str
    status: str
    score: float
    block_on_fail: bool
""")

write_py(base + "runtime/evals/runner.py", """
from .report import EvalReport

class QualityGateRunner:
    def run_gates(self) -> EvalReport:
        return EvalReport("passed", [])
""")

write_py(base + "runtime/evals/report.py", """
from dataclasses import dataclass
from typing import List
from .gate import GateResult

@dataclass
class EvalReport:
    final_status: str
    gate_results: List[GateResult]
""")

print("Generated runtime parts 8 to 12.")
