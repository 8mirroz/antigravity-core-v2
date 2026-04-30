#!/usr/bin/env python3
import os
import sys
import yaml
import re
import argparse
from pathlib import Path

class RepoDoctor:
    def __init__(self, policy_path):
        self.policy_path = Path(policy_path)
        self.root_dir = self.policy_path.parent.parent.parent
        self.policy = self.load_policy()
        self.violations = []
        self.checks_run = 0

    def load_policy(self):
        try:
            with open(self.policy_path, 'r') as f:
                return yaml.safe_load(f)
        except Exception as e:
            print(f"Error loading policy: {e}")
            sys.exit(1)

    def log_violation(self, category, message, path=None):
        self.violations.append({
            "category": category,
            "message": message,
            "path": str(path) if path else "N/A"
        })

    def check_root_hygiene(self):
        print("Checking Root Hygiene...")
        self.checks_run += 1
        allowed = self.policy['hygiene']['root_policy']['allowed_files']
        prohibited_patterns = self.policy['hygiene']['root_policy']['prohibited_patterns']

        for item in self.root_dir.iterdir():
            if item.is_file():
                # Ignore git ignored files if possible, but for hygiene we check absolute allowed list
                if item.name not in allowed and not item.name.startswith('.'):
                    # Check against prohibited patterns
                    is_prohibited = any(item.match(p) for p in prohibited_patterns)
                    if is_prohibited:
                        self.log_violation("ROOT_HYGIENE", f"Prohibited file found: {item.name}", item)
                    else:
                        self.log_violation("ROOT_HYGIENE", f"Unrecognized file in root: {item.name}", item)
            
            # Check for shims
            if item.name in ["AGENTS.md", "RULES.md", "CLAUDE.md", "QWEN.md"]:
                self.verify_shim(item)

    def verify_shim(self, path):
        try:
            content = path.read_text()
            if "configs/agents/" not in content:
                self.log_violation("SHIM_INTEGRITY", f"Root file is not a valid shim (missing reference to configs/agents/)", path)
        except Exception as e:
            self.log_violation("SHIM_INTEGRITY", f"Error reading root file: {e}", path)

    def check_path_normalization(self):
        print("Checking Path Normalization...")
        self.checks_run += 1
        docs_dir = self.root_dir / "docs"
        if not docs_dir.exists():
            return

        kebab_regex = re.compile(r'^[a-z0-9\-\.]+$')
        ignored_patterns = self.policy['hygiene'].get('path_hygiene', {}).get('ignored_patterns', ["README.md", "LICENSE"])

        for root, dirs, files in os.walk(docs_dir):
            for name in dirs + files:
                path = Path(root) / name
                rel_path = str(path.relative_to(self.root_dir))
                
                # Check if ignored
                is_ignored = any(path.match(p) or name == p for p in ignored_patterns)
                if is_ignored or name.startswith('.'):
                    continue
                    
                # Check kebab-case
                if not kebab_regex.match(name):
                    self.log_violation("PATH_HYGIENE", f"Non-kebab-case name found: {name}", path)
                
                # Check for scripts in docs
                if path.suffix in ['.sh', '.py', '.js', '.ts', '.bat'] and path.is_file():
                    self.log_violation("DOCS_POLICY", "Executable script found inside docs/ directory", path)

    def check_agent_config_integrity(self):
        print("Checking Agent Config Integrity...")
        self.checks_run += 1
        agent_configs_dir = self.root_dir / "configs" / "agents"
        if not agent_configs_dir.exists():
            self.log_violation("AGENT_CONFIG", "Canonical agent configs directory missing: configs/agents/", agent_configs_dir)
            return

        protected = self.policy['governance']['protected_files']
        # For now, just check if the basic set exists
        required = ["AGENTS.md", "RULES.md", "CLAUDE.md", "QWEN.md"]
        for req in required:
            if not (agent_configs_dir / req).exists():
                self.log_violation("AGENT_CONFIG", f"Missing canonical file: {req}", agent_configs_dir / req)

    def report(self, output_format="text"):
        if not self.violations:
            print("\n✅ Repository is healthy! All checks passed.")
            return True
        
        print(f"\n❌ Found {len(self.violations)} hygiene violations:")
        for v in self.violations:
            print(f"  - [{v['category']}] {v['message']}")
            print(f"    Path: {v['path']}")
        
        return False

def main():
    parser = argparse.ArgumentParser(description="Antigravity Repo Doctor — Hygiene Enforcement Tool")
    parser.add_argument("--policy", default="configs/governance/repository_policy.yaml", help="Path to policy YAML")
    parser.add_argument("--format", choices=["text", "json"], default="text", help="Output format")
    args = parser.parse_args()

    doctor = RepoDoctor(args.policy)
    doctor.check_root_hygiene()
    doctor.check_path_normalization()
    doctor.check_agent_config_integrity()
    
    success = doctor.report(args.format)
    sys.exit(0 if success else 1)

if __name__ == "__main__":
    main()
