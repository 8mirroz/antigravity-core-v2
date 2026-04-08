import os
import sys

# Simulation of Obsidian Vault path and new Wiki core
VAULT_PATHS = [
    os.getenv("VAULT_PATH", "docs/vault"),
    "wiki/_logs",
    "wiki/_briefs"
]

def get_dna(agent_id, task_keywords):
    dna_notes = []
    # Search for #[agent_id] or #agent_id (flexible)
    patterns = [f"#{agent_id}", f"#[{agent_id}]", f"- {agent_id}"]
    
    for vault_dir in VAULT_PATHS:
        if not os.path.exists(vault_dir):
            continue
            
        for root, dirs, files in os.walk(vault_dir):
            for f in files:
                if f.endswith(".md"):
                    path = os.path.join(root, f)
                    with open(path, "r") as file:
                        content = file.read()
                        match_found = any(p in content for p in patterns) or \
                                      any(kw.lower() in content.lower() for kw in task_keywords if len(kw) > 3)
                        
                        if match_found:
                            dna_notes.append(content[:500]) # Take snippet
    
    if not dna_notes:
        return ""
        
    dna_block = "\n<collective-wisdom>\n"
    dna_block += "Relevant insights from Living Memory Mesh:\n"
    for note in dna_notes[:3]: # Top 3
        dna_block += f"- {note.strip()}\n"
    dna_block += "</collective-wisdom>\n"
    
    return dna_block

if __name__ == "__main__":
    if len(sys.argv) < 3:
        print("Usage: python3 dna_injector.py <agent_id> <keywords...>")
    else:
        dna = get_dna(sys.argv[1], sys.argv[2:])
        print(dna)
