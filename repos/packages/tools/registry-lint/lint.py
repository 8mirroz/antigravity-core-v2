#!/usr/bin/env python3
import yaml
import os
import sys

def lint_registry(registry_dir="configs/registry"):
    print("Linting Unified Agent Registry...")
    agents_dir = os.path.join(registry_dir, "agents")
    errors = 0
    count = 0
    
    for root, _, files in os.walk(agents_dir):
        for f in files:
            if f.endswith(".md"):
                count += 1
                # Simplified check for frontmatter
                with open(os.path.join(root, f), 'r') as file:
                    content = file.read()
                    if not content.startswith("---"):
                        print(f"❌ Error: Missing YAML frontmatter in {f}")
                        errors += 1
    
    print(f"Scanned {count} canonical agents.")
    if errors == 0:
        print("✅ Registry lint passed.")
        return 0
    else:
        print(f"❌ Found {errors} errors.")
        return 1

if __name__ == "__main__":
    sys.exit(lint_registry())
