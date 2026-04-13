import os
import re
import yaml
from pathlib import Path
from datetime import datetime

# Canonical Vault Path
VAULT_PATH = Path("~/antigravity-vault").expanduser()

TYPE_MAPPING = {
    "research": "research",
    "knowledge/ki": "ki",
    "memory/sessions": "session",
    "projects": "project",
    "research/discussions": "discussion",
    "research/candidates": "candidate"
}

def get_heuristic_type(file_path):
    try:
        rel_path = str(file_path.relative_to(VAULT_PATH))
        for key, val in TYPE_MAPPING.items():
            if rel_path.startswith(key):
                return val
    except Exception:
        pass
    return "document"

def fix_frontmatter(file_path, dry_run=True):
    """
    Checks if a markdown file has unclosed YAML frontmatter and fixes it.
    Also heals missing required fields (type, created).
    """
    try:
        with open(file_path, 'r', encoding='utf-8') as f:
            content = f.read()
    except Exception as e:
        print(f"Error reading {file_path}: {e}")
        return False

    if not content.startswith("---"):
        return False

    # 1. Syntax Fix (Closing ---)
    lines = content.splitlines()
    if len(lines) < 2:
        return False

    has_closing = False
    closing_index = -1
    
    for i, line in enumerate(lines[1:], 1):
        if line.strip() == "---":
            has_closing = True
            closing_index = i
            break
        if line.startswith("#"):
            break

    if not has_closing:
        last_yaml_line = 0
        for i, line in enumerate(lines[1:], 1):
            if line.startswith("#"):
                last_yaml_line = i - 1
                break
            if line.startswith("- ") and ":" not in line:
               last_yaml_line = i - 1
               break
            if ":" in line or line.strip() == "":
                continue
            else:
                last_yaml_line = i - 1
                break
        
        if last_yaml_line > 0:
            new_lines = lines[:last_yaml_line + 1] + ["---"] + lines[last_yaml_line + 1:]
            content = "\n".join(new_lines)
            if not dry_run:
                with open(file_path, 'w', encoding='utf-8') as f:
                    f.write(content)
                print(f"[FIXED SYNTAX] {file_path.name}")
            else:
                print(f"[DRY-RUN] Would fix syntax for {file_path.name}")
            # Refresh lines for next step
            lines = content.splitlines()

    # 2. Field Injection
    try:
        # Re-check closing index
        closing_index = -1
        for i, line in enumerate(lines[1:], 1):
            if line.strip() == "---":
                closing_index = i
                break
        
        if closing_index != -1:
            fm_lines = lines[1:closing_index]
            fm = yaml.safe_load("\n".join(fm_lines)) or {}
            
            updated = False
            if "type" not in fm:
                fm["type"] = get_heuristic_type(file_path)
                updated = True
            if "created" not in fm:
                mtime = datetime.fromtimestamp(file_path.stat().st_mtime).strftime("%Y-%m-%d")
                fm["created"] = mtime
                updated = True
                
            if updated:
                if dry_run:
                    print(f"[DRY-RUN] Would inject missing fields in {file_path.name}: {fm}")
                else:
                    new_fm_block = yaml.dump(fm, sort_keys=False).strip()
                    new_content = "---\n" + new_fm_block + "\n---\n" + "\n".join(lines[closing_index+1:])
                    with open(file_path, 'w', encoding='utf-8') as f:
                        f.write(new_content)
                    print(f"[HEALED FIELDS] {file_path.name}")
                return True
    except Exception as e:
        print(f"Error healing {file_path.name}: {e}")

    return not dry_run and not has_closing # Return true if we fixed syntax in step 1

def main():
    import argparse
    parser = argparse.ArgumentParser(description="Fix malformed frontmatter and maturity fields in Obsidian Vault.")
    parser.add_argument("--force", action="store_true", help="Apply fixes (not dry-run).")
    args = parser.parse_args()

    count = 0
    for root, dirs, files in os.walk(VAULT_PATH):
        for file in files:
            if file.endswith(".md"):
                file_path = Path(root) / file
                if fix_frontmatter(file_path, dry_run=not args.force):
                    count += 1
    
    print(f"\nTotal files processed: {count}")

if __name__ == "__main__":
    main()
