import os
import yaml
from pathlib import Path

class UnifiedRouter:
    def __init__(self, base_dir: Path):
        self.base_dir = base_dir
        self.agents_dir = self.base_dir / "configs" / "agents"
        
    def route_task(self, task_complexity: str, task_type: str) -> str:
        """
        Determines the appropriate agent role for a given task.
        In a full implementation, this uses router_policy.yaml rules.
        """
        print(f"Routing task... Complexity: {task_complexity}, Type: {task_type}")
        
        if task_complexity in ["C4", "C5"]:
            return "planner"
        elif task_type in ["review", "audit"]:
            return "reviewer"
        else:
            return "coder"

    def get_agent_config(self, role_id: str) -> dict:
        agent_file = self.agents_dir / f"{role_id}.yaml"
        if not agent_file.exists():
            raise FileNotFoundError(f"Agent role '{role_id}' not found.")
            
        with open(agent_file, 'r') as f:
            return yaml.safe_load(f)

if __name__ == "__main__":
    router = UnifiedRouter(Path(__file__).resolve().parent.parent.parent)
    role = router.route_task("C3", "code")
    print(f"Selected role: {role}")
    config = router.get_agent_config(role)
    print(f"Role Config: {config}")
