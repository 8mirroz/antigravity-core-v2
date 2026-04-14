#!/usr/bin/env python3
import sys
import os
import json
from pathlib import Path

# Add src to path
sys.path.append(str(Path(__file__).parent.parent / "src"))

from agent_os.swarm.drift_validator_node import DriftValidatorNode

def get_git_changes():
    """Fetch changed files from git."""
    try:
        import subprocess
        # Get staged and unstaged changes
        cmd = ["git", "diff", "--name-only", "HEAD"]
        output = subprocess.check_output(cmd).decode("utf-8")
        files = output.splitlines()
        
        # Also get untracked files
        cmd_untracked = ["git", "ls-files", "--others", "--exclude-standard"]
        output_untracked = subprocess.check_output(cmd_untracked).decode("utf-8")
        files.extend(output_untracked.splitlines())
        
        return list(set(files))
    except Exception:
        return []

def main():
    workspace_root = os.environ.get("WORKSPACE_ROOT", os.getcwd())
    validator = DriftValidatorNode(workspace_root)
    
    # Get files from CLI args or Git
    changed_files = sys.argv[1:]
    if not changed_files:
        changed_files = get_git_changes()
    
    if not changed_files:
        print(json.dumps({"status": "clean", "message": "No changes detected."}, indent=2))
        sys.exit(0)
        
    report = validator.validate_workspace_integrity(changed_files)
    
    # Print as JSON for programmatic consumption
    print(json.dumps(report, indent=2))
    
    if report["status"] == "violation":
        if report["risk_level"] in ["high", "critical"]:
            sys.exit(1)
            
    sys.exit(0)

if __name__ == "__main__":
    main()
