#!/usr/bin/env python3
"""
vault_maturity_audit.py — L2 Governance Audit for Antigravity Memory.
Checks vault health, metadata drift, and calculates maturity metrics.

Usage:
    python3 scripts/obsidian/vault_maturity_audit.py
"""

import os
import yaml
import re
from pathlib import Path
from datetime import datetime

# Path resolution
REPO_ROOT = Path(__file__).resolve().parent.parent.parent
VAULT_PATH = Path(os.getenv("VAULT_PATH", "~/antigravity-vault")).expanduser()
AUDIT_SCHEMA_PATH = REPO_ROOT / "configs/orchestrator/memory_audit_schema.yaml"

def load_schema():
    if not AUDIT_SCHEMA_PATH.exists():
        return {}
    with open(AUDIT_SCHEMA_PATH, 'r') as f:
        return yaml.safe_load(f)

def check_file_maturity(file_path: Path):
    """Check a single file for maturity markers (frontmatter)."""
    try:
        content = file_path.read_text()
        if not content.startswith("---"):
            return "missing_frontmatter"
        
        parts = content.split("---")
        if len(parts) < 3:
            return "unclosed_frontmatter"
            
        fm_block = parts[1]
        
        # Try YAML load first
        try:
            fm = yaml.safe_load(fm_block)
            if not fm: return "empty_frontmatter"
            
            required = ["type", "created"]
            missing = [f for f in required if f not in fm]
            if missing: return f"missing_fields_{'_'.join(missing)}"
            return "healthy"
        except yaml.YAMLError:
            # Fallback for templates: use regex to find fields even if YAML is malformed due to Templater tags
            has_type = re.search(r"^type:\s*.+", fm_block, re.MULTILINE)
            has_created = re.search(r"^created:\s*.+", fm_block, re.MULTILINE)
            
            if has_type and has_created:
                return "healthy"
            
            missing = []
            if not has_type: missing.append("type")
            if not has_created: missing.append("created")
            return f"missing_fields_{'_'.join(missing)}"
            
    except Exception as e:
        return f"error_{str(e)}"

def run_audit(vault_path=None, quiet=False):
    target_vault = Path(vault_path) if vault_path else VAULT_PATH
    if not quiet:
        print(f"--- Antigravity Vault Maturity Audit ---")
        print(f"Vault Path: {target_vault}")
    
    if not target_vault.exists():
        if not quiet:
            print(f"❌ Error: Vault not found at {target_vault}")
        return {"pollution_ratio": 1.0, "status": "error"}

    schema = load_schema()
    metrics = {
        "total_files": 0,
        "healthy_files": 0,
        "drift_files": 0,
        "by_type": {},
        "issues": []
    }

    # Scan directories
    for root, dirs, files in os.walk(target_vault):
        if ".obsidian" in root or ".git" in root:
            continue
            
        for name in files:
            if not name.endswith(".md"):
                continue
                
            metrics["total_files"] += 1
            fpath = Path(root) / name
            status = check_file_maturity(fpath)
            
            if status == "healthy":
                metrics["healthy_files"] += 1
            else:
                metrics["drift_files"] += 1
                metrics["issues"].append(f"{status}: {fpath.relative_to(target_vault)}")

    # Calculate basic Pollution Ratio (metric from schema)
    pollution_ratio = (metrics["drift_files"] / metrics["total_files"]) if metrics["total_files"] > 0 else 0
    target_pollution = 0.07 # from schema
    
    if not quiet:
        print(f"\nSummary:")
        print(f"  Total Memory Items: {metrics['total_files']}")
        print(f"  Healthy: {metrics['healthy_files']}")
        print(f"  Drift Detected: {metrics['drift_files']}")
        print(f"  Pollution Ratio: {pollution_ratio:.2%} (Target: < {target_pollution:.2%})")

        if pollution_ratio > target_pollution:
            print(f"⚠️  WARNING: Memory pollution exceeds target threshold!")

    if not quiet and metrics["issues"]:
        print(f"\nTop Issues (First 10):")
        for issue in metrics["issues"][:10]:
            print(f"  - {issue}")

    # Generate Audit Record
    audit_record = {
        "timestamp": datetime.now().isoformat(),
        "vault_health": "stable" if pollution_ratio < target_pollution else "warning",
        "pollution_ratio": pollution_ratio,
        "target_pollution_ratio": target_pollution,
        "metrics": {
            "total_items": metrics["total_files"],
            "healthy_items": metrics["healthy_files"]
        }
    }
    
    # Save audit record to vault/04_Sessions or .agent/memory/audit/
    output_dir = REPO_ROOT / ".agent/memory/audit"
    output_dir.mkdir(parents=True, exist_ok=True)
    with open(output_dir / f"audit_{datetime.now().strftime('%Y%m%d_%H%M%S')}.yaml", 'w') as f:
        yaml.dump(audit_record, f)
    
    if not quiet:
        print(f"\nAudit record saved to .agent/memory/audit/")
    
    return audit_record

if __name__ == "__main__":
    run_audit()
