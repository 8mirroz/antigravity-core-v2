import os
import yaml
import shutil
import re

REGISTRY_BASE = "configs/registry"
REPO_BASE = "sandbox/importers/repos"

def sanitize_id(name):
    return re.sub(r'[^a-z0-9-]', '-', name.lower())

def import_wshobson():
    print("[IMPORT] wshobson/agents...")
    src = os.path.join(REPO_BASE, "wshobson/plugins")
    dest_agents = os.path.join(REGISTRY_BASE, "agents/imported/wshobson")
    os.makedirs(dest_agents, exist_ok=True)
    
    for root, dirs, files in os.walk(src):
        if "agents" in root:
            for f in files:
                if f.endswith(".md"):
                    path = os.path.join(root, f)
                    with open(path, 'r', encoding='utf-8') as file:
                        content = file.read()
                        # Extract name from frontmatter if possible
                        match = re.search(r'^---\s*\n(.*?)\n---', content, re.DOTALL)
                        agent_id = sanitize_id(f.replace(".md", ""))
                        
                        target_path = os.path.join(dest_agents, f"{agent_id}.md")
                        shutil.copy2(path, target_path)
    print(f"[OK] wshobson imported to {dest_agents}")

def import_agentsys():
    print("[IMPORT] agent-sh/agentsys...")
    src_skills = os.path.join(REPO_BASE, "agentsys/meta/skills")
    dest_skills = os.path.join(REGISTRY_BASE, "skills/imported/agentsys")
    os.makedirs(dest_skills, exist_ok=True)
    
    for skill_dir in os.listdir(src_skills):
        skill_path = os.path.join(src_skills, skill_dir)
        if os.path.isdir(skill_path):
            skill_md = os.path.join(skill_path, "SKILL.md")
            if os.path.exists(skill_md):
                # We save it as .yaml if we want to match our schema, 
                # but for now let's keep MD if that's easier for the LLM to read.
                # Actually our schema for skills is YAML.
                shutil.copy2(skill_md, os.path.join(dest_skills, f"{sanitize_id(skill_dir)}.md"))
    print(f"[OK] agentsys skills imported to {dest_skills}")

def import_souls():
    print("[IMPORT] Souls Directory...")
    src = os.path.join(REPO_BASE, "souls-directory")
    dest = os.path.join(REGISTRY_BASE, "agents/imported/souls")
    os.makedirs(dest, exist_ok=True)
    
    # souls usually has SOUL.md files
    for root, dirs, files in os.walk(src):
        for f in files:
            if f.endswith(".md") and "SOUL" in f:
                path = os.path.join(root, f)
                # Use folder name as agent id
                folder_name = os.path.basename(root)
                agent_id = sanitize_id(folder_name)
                shutil.copy2(path, os.path.join(dest, f"{agent_id}.md"))
    print(f"[OK] Souls imported to {dest}")

if __name__ == "__main__":
    import_wshobson()
    import_agentsys()
    import_souls()
