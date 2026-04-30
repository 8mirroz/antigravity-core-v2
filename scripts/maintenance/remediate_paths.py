#!/usr/bin/env python3
import os
import re
import shutil
from pathlib import Path

def to_kebab_case(name):
    # Skip SKILL.md and README.md
    if name in ["SKILL.md", "README.md", "LICENSE"]:
        return name
        
    # Handle dates and timestamps specifically
    name = re.sub(r'(\d{4})(\d{2})(\d{2})', r'\1-\2-\3', name)
    name = re.sub(r'(\d{4}-\d{2}-\d{2})_(\d{6})', r'\1-\2', name)
    
    # Standard snake to kebab
    name = name.replace('_', '-')
    
    # PascalCase/camelCase to kebab
    name = re.sub(r'([a-z0-9])([A-Z])', r'\1-\2', name).lower()
    
    # Remove double dashes
    name = re.sub(r'-+', '-', name)
    
    # Handle .DS_Store
    if name == ".ds-store":
        return ".ds-store"
        
    return name

def remediate():
    root = Path.cwd()
    docs_dir = root / "docs"
    legacy_scripts_dir = root / "scripts" / "legacy-archive"
    legacy_scripts_dir.mkdir(parents=True, exist_ok=True)
    
    # Bottom-up walk to rename sub-items before their parents
    for path in sorted(docs_dir.rglob('*'), key=lambda x: len(str(x)), reverse=True):
        if not path.exists():
            continue
            
        if path.name in ["README.md", "LICENSE", "SKILL.md"]:
            continue
            
        # Detect scripts in docs
        if path.suffix in ['.sh', '.py', '.bat', '.ts'] and path.is_file():
            new_path = legacy_scripts_dir / to_kebab_case(path.name)
            print(f"Moving script: {path.relative_to(root)} -> {new_path.relative_to(root)}")
            shutil.move(str(path), str(new_path))
            continue
            
        # Detect non-kebab-case
        kebab_name = to_kebab_case(path.name)
        if kebab_name != path.name:
            new_path = path.parent / kebab_name
            if not new_path.exists():
                print(f"Renaming: {path.relative_to(root)} -> {new_path.relative_to(root)}")
                os.rename(str(path), str(new_path))
            else:
                # If it's a directory and it exists, move contents into it
                if path.is_dir():
                    print(f"Merging: {path.relative_to(root)} -> {new_path.relative_to(root)}")
                    for item in path.iterdir():
                        shutil.move(str(item), str(new_path / item.name))
                    path.rmdir()
                else:
                    print(f"Conflict: {new_path.relative_to(root)} already exists. Skipping.")

if __name__ == "__main__":
    remediate()
