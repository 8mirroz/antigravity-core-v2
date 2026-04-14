import os
import json
import logging
from pathlib import Path
from typing import Dict, List, Any, Optional
from dataclasses import dataclass, asdict

@dataclass
class DriftViolation:
    file_path: str
    rule_id: str
    severity: str
    message: str

class DriftValidatorNode:
    """
    Automated validator node for Swarm missions.
    Checks workspace drift against configs/rules/01_WORKSPACE_OPS.md.
    """
    
    def __init__(self, repo_root: str):
        self.repo_root = Path(repo_root)
        self.rules_path = self.repo_root / "configs/rules"
        self.logger = logging.getLogger("DriftValidator")

    def validate_workspace_integrity(self, changed_files: List[str]) -> Dict[str, Any]:
        """
        Main entry point for drift validation.
        """
        violations = []
        
        # Rule 1: Placement Checks
        violations.extend(self._check_placement(changed_files))
        
        # Rule 2: Structural Isolation Checks
        violations.extend(self._check_structural_isolation(changed_files))

        # Rule 3: Source Root Checks
        violations.extend(self._check_source_root(changed_files))
        
        status = "clean" if not violations else "drift_detected"
        risk_level = "low"
        if any(v.severity == "high" for v in violations):
            risk_level = "high"
        elif any(v.severity == "critical" for v in violations):
            risk_level = "critical"
        
        return {
            "status": status,
            "risk_level": risk_level,
            "violations": [asdict(v) for v in violations],
            "timestamp": "2026-04-14T06:23:00Z" # TODO: dynamic timestamp
        }

    def _check_placement(self, files: List[str]) -> List[DriftViolation]:
        violations = []
        for f in files:
            path = Path(f)
            # Forbidden writing to root (except known allowed files)
            if len(path.parts) == 1 and path.suffix not in [".md", ".json", ".yaml", ".lock"]:
                 violations.append(DriftViolation(
                     file_path=f,
                     rule_id="PLACEMENT_ROOT_FORBIDDEN",
                     severity="high",
                     message="Writing non-metadata files to workspace root is forbidden."
                 ))
            
            # Forbidden creating rogue top-level directories
            if len(path.parts) > 1 and path.parts[0] not in ["repos", "configs", "docs", "sandbox", "templates", ".agent", ".github", ".gemini", "scripts", ".qwen", ".pytest_cache"]:
                violations.append(DriftViolation(
                    file_path=f,
                    rule_id="ROGUE_TOP_LEVEL_DIR",
                    severity="critical",
                    message=f"Creating rogue top-level directory '{path.parts[0]}' is forbidden."
                ))
        return violations

    def _check_structural_isolation(self, files: List[str]) -> List[DriftViolation]:
        """Check for nested Node projects or other isolation breaches."""
        violations = []
        for f in files:
            if f.endswith("package.json"):
                path = Path(f)
                # If it's deeper than level 3, might be suspicious nesting
                if len(path.parts) > 4: 
                    violations.append(DriftViolation(
                        file_path=f,
                        rule_id="SUSPICIOUS_NESTING",
                        severity="medium",
                        message="Nested package.json detected. Verify isolation policy."
                    ))
        return violations

    def _check_source_root(self, files: List[str]) -> List[DriftViolation]:
        """Ensure logic in repos/ stays within /src."""
        violations = []
        for f in files:
            path = Path(f)
            if "repos" in path.parts and path.suffix in [".py", ".ts", ".js"]:
                # Logic should be in a 'src' directory inside the project
                if "src" not in path.parts and "dist" not in path.parts and "tests" not in path.parts and "scripts" not in path.parts and "global_workflows" not in path.parts:
                    violations.append(DriftViolation(
                        file_path=f,
                        rule_id="SOURCE_ROOT_MISPLACEMENT",
                        severity="medium",
                        message="Source code found outside of expected 'src/' or 'tests/' directory."
                    ))
        return violations

    def apply_rollback(self, violation_report: Dict[str, Any]) -> bool:
        """
        Attempt to revert changes that caused drift.
        In this implementation, it suggests using git checkout.
        """
        if violation_report["status"] == "clean":
            return True
            
        self.logger.warning("Critical drift detected. Rollback sequence initiated.")
        # Actual implementation would call git revert or git checkout -- <files>
        # For safety, we just log the requirement here as a 'virtual rollback'
        # unless integrated with a git tool.
        return False

if __name__ == "__main__":
    # Basic CLI for testing
    import sys
    node = DriftValidatorNode(os.getcwd())
    result = node.validate_workspace_integrity(sys.argv[1:])
    print(json.dumps(result, indent=2))
