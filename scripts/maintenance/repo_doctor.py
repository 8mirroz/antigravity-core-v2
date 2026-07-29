#!/usr/bin/env python3
from __future__ import annotations

import argparse
import os
import re
import subprocess
import sys
from pathlib import Path, PurePosixPath

import yaml

SCRIPT_ROOT = Path(__file__).resolve().parents[1]
if str(SCRIPT_ROOT) not in sys.path:
    sys.path.insert(0, str(SCRIPT_ROOT))

from _repo import detect_repo_root, resolve_from_repo_root

class RepoDoctor:
    def __init__(self, policy_path):
        self.root_dir = detect_repo_root(Path(__file__))
        self.policy_path = resolve_from_repo_root(self.root_dir, policy_path)
        self.policy = self.load_policy()
        inventory_path = self.policy["governance"].get("inventory_manifest")
        self.inventory_path = resolve_from_repo_root(self.root_dir, inventory_path) if inventory_path else None
        self.inventory = self.load_inventory()
        self.violations = []
        self.checks_run = 0

    def load_policy(self):
        try:
            with open(self.policy_path, 'r') as f:
                return yaml.safe_load(f)
        except Exception as e:
            print(f"Error loading policy: {e}")
            sys.exit(1)

    def load_inventory(self):
        if not self.inventory_path:
            return {}
        try:
            with open(self.inventory_path, 'r') as f:
                return yaml.safe_load(f) or {}
        except Exception as e:
            self.log_violation("INVENTORY", f"Error loading inventory manifest: {e}", self.inventory_path)
            return {}

    def log_violation(self, category, message, path=None):
        self.violations.append({
            "category": category,
            "message": message,
            "path": str(path) if path else "N/A"
        })

    def _matches_any_pattern(self, rel_path: str, patterns: list[str]) -> bool:
        path_obj = PurePosixPath(rel_path)
        return any(path_obj.match(pattern) for pattern in patterns)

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
            canonical_refs = {
                "AGENTS.md": "configs/agents/AGENTS.md",
                "CLAUDE.md": "configs/agents/CLAUDE.md",
                "QWEN.md": "configs/agents/QWEN.md",
                "RULES.md": "configs/agents/RULES.md",
            }
            expected = canonical_refs.get(path.name)
            if expected and expected not in content:
                self.log_violation("SHIM_INTEGRITY", f"Root file is not a valid shim (missing reference to {expected})", path)
        except Exception as e:
            self.log_violation("SHIM_INTEGRITY", f"Error reading root file: {e}", path)

    def check_path_normalization(self):
        print("Checking Path Normalization...")
        self.checks_run += 1
        docs_dir = self.root_dir / "docs"
        if not docs_dir.exists():
            return

        kebab_regex = re.compile(r'^[a-z0-9\-\.]+$')
        path_hygiene = self.policy['hygiene'].get('path_hygiene', {})
        ignored_patterns = path_hygiene.get('ignored_patterns', ["README.md", "LICENSE"])
        exempt_patterns = path_hygiene.get('exempt_path_patterns', [])

        for root, dirs, files in os.walk(docs_dir):
            for name in dirs + files:
                path = Path(root) / name
                rel_path = str(path.relative_to(self.root_dir))
                
                # Check if ignored
                is_ignored = any(path.match(p) or name == p for p in ignored_patterns)
                if is_ignored or name.startswith('.'):
                    continue
                if self._matches_any_pattern(rel_path, exempt_patterns):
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

    def check_inventory_manifest(self):
        print("Checking Repo Inventory Manifest...")
        self.checks_run += 1
        if not self.inventory_path or not self.inventory_path.exists():
            self.log_violation("INVENTORY", "Repo inventory manifest is missing", self.inventory_path)
            return
        top_level = self.inventory.get("top_level", {})
        ignored = set(self.inventory.get("top_level_ignored_patterns", []))
        for item in self.root_dir.iterdir():
            if item.name.startswith(".") or item.name in ignored or item.is_symlink() or item.is_file():
                continue
            if item.name not in top_level:
                self.log_violation("INVENTORY", f"Top-level path is not classified in repo inventory manifest: {item.name}", item)

    def _git_tracked_paths(self):
        result = subprocess.run(
            ["git", "ls-files"],
            cwd=self.root_dir,
            capture_output=True,
            text=True,
            check=False,
        )
        if result.returncode != 0:
            self.log_violation("GIT_STATE", "Unable to enumerate tracked files via git ls-files")
            return []
        return [line.strip() for line in result.stdout.splitlines() if line.strip()]

    def check_tracked_generated_artifacts(self):
        print("Checking Tracked Generated Artifacts...")
        self.checks_run += 1
        patterns = self.inventory.get("generated_artifact_patterns", [])
        for rel_path in self._git_tracked_paths():
            if self._matches_any_pattern(rel_path, patterns):
                self.log_violation("GENERATED_ARTIFACT", f"Tracked generated artifact detected: {rel_path}", self.root_dir / rel_path)

    def check_gitlink_mappings(self):
        print("Checking External Gitlink Mappings...")
        self.checks_run += 1
        ls_files = subprocess.run(
            ["git", "ls-files", "-s"],
            cwd=self.root_dir,
            capture_output=True,
            text=True,
            check=False,
        )
        if ls_files.returncode != 0:
            self.log_violation("GIT_STATE", "Unable to enumerate git index modes")
            return

        gitlinks = []
        for line in ls_files.stdout.splitlines():
            parts = line.split(None, 3)
            if len(parts) == 4 and parts[0] == "160000":
                gitlinks.append(parts[3])

        gitmodules_path = self.root_dir / ".gitmodules"
        mapped_paths = set()
        if gitmodules_path.exists():
            for raw_line in gitmodules_path.read_text(encoding="utf-8").splitlines():
                line = raw_line.strip()
                if line.startswith("path ="):
                    mapped_paths.add(line.split("=", 1)[1].strip())

        managed_prefixes = []
        for entry in self.inventory.get("major_subtrees", []):
            if entry.get("class") != "core":
                managed_prefixes.append(entry["path"].rstrip("/"))

        for gitlink in gitlinks:
            managed_by_inventory = any(
                gitlink == prefix or gitlink.startswith(prefix + "/")
                for prefix in managed_prefixes
            )
            if gitlink not in mapped_paths and not managed_by_inventory:
                self.log_violation("GITLINK", f"Gitlink is not declared in .gitmodules: {gitlink}", self.root_dir / gitlink)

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
    doctor.check_inventory_manifest()
    doctor.check_tracked_generated_artifacts()
    doctor.check_gitlink_mappings()
    
    success = doctor.report(args.format)
    sys.exit(0 if success else 1)

if __name__ == "__main__":
    main()
