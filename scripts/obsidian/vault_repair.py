#!/usr/bin/env python3
import os
import sys
from pathlib import Path
from datetime import datetime

def get_file_type(path: Path) -> str:
    """Determine note type based on parent directory."""
    if "ki" in path.parts:
        return "knowledge-item"
    if "adr" in path.parts:
        return "adr"
    if "guides" in path.parts:
        return "guide"
    if "decisions" in path.parts:
        return "decision"
    if "sessions" in path.parts:
        return "session"
    if "archive" in path.parts:
        return "archive"
    if "architecture" in path.parts:
        return "architecture"
    return "knowledge"

def repair_file(file_path: Path):
    """Inject or fix frontmatter."""
    try:
        content = file_path.read_text()
        note_type = get_file_type(file_path)
        
        # Check for malformed opening
        if content.startswith("---") and not content.startswith("---\n"):
            # Move content after --- to a new line
            content = "---\n" + content[3:]
        
        if content.startswith("---\n"):
            parts = content.split("---\n", 2)
            if len(parts) >= 3:
                header = parts[1]
                body = parts[2]
                modified = False
                
                if "type:" not in header:
                    header = f"type: {note_type}\n" + header
                    modified = True
                if "created:" not in header:
                    created_date = datetime.fromtimestamp(file_path.stat().st_mtime).strftime("%Y-%m-%d")
                    header = header + f"created: {created_date}\n"
                    modified = True
                
                if modified:
                    file_path.write_text(f"---\n{header}---\n{body}")
                    return True
            return False

        # No frontmatter at all
        created_date = datetime.fromtimestamp(file_path.stat().st_mtime).strftime("%Y-%m-%d")
        new_content = f"""---
type: {note_type}
created: {created_date}
tags: [synced, healed]
---

{content}"""
        file_path.write_text(new_content)
        return True
    except Exception as e:
        print(f"Error repairing {file_path}: {e}")
        return False

def main():
    vault_path = os.environ.get("VAULT_PATH")
    if not vault_path:
        print("VAULT_PATH not set in environment.")
        sys.exit(1)
    
    vault = Path(vault_path).expanduser()
    if not vault.exists():
        print(f"Vault path {vault} does not exist.")
        sys.exit(1)

    print(f"Repairing vault at {vault}...")
    repaired_count = 0
    total_count = 0

    for ext in ["*.md", "**/*.md"]:
        for f in vault.rglob("*.md"):
            if ".obsidian" in f.parts:
                continue
            total_count += 1
            if repair_file(f):
                repaired_count += 1

    print(f"Finished. Repaired {repaired_count} out of {total_count} files.")

if __name__ == "__main__":
    main()
