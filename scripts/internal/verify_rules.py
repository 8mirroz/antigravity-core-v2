import os
import yaml
import sys

def verify_rules():
    registry_path = "configs/rules/rules.registry.yaml"
    rules_dir = "configs/rules/"
    
    if not os.path.exists(registry_path):
        print(f"Error: Registry not found at {registry_path}")
        return False

    with open(registry_path, 'r') as f:
        registry = yaml.safe_load(f)

    active_files = [entry['path'] for entry in registry['entries']]
    existing_files = [os.path.join(rules_dir, f) for f in os.listdir(rules_dir) if f.endswith('.md') or f.endswith('.yaml')]

    # Check for missing files
    missing = [f for f in active_files if not os.path.exists(f)]
    if missing:
        print(f"CRITICAL: Missing rule files defined in registry: {missing}")
        return False

    # Check for unmanaged files (Potential Drift)
    unmanaged = [f for f in existing_files if f not in active_files and not f.endswith('.old')]
    if unmanaged:
        print(f"WARNING: Unmanaged rule files found in {rules_dir}: {unmanaged}")
        print("These should be added to registry or renamed to .old")

    print("Success: Rules system v2 integrity verified.")
    return True

if __name__ == "__main__":
    if verify_rules():
        sys.exit(0)
    else:
        sys.exit(1)
