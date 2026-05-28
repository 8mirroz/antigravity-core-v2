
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
