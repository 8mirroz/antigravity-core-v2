import os
import sys
import yaml
import time
from datetime import datetime

REGISTRY_SKILLS_PATH = "configs/registry/skills"

def find_skill_file(skill_id):
    # Search for the skill yaml file by ID inside REGISTRY_SKILLS_PATH
    for root, _, files in os.walk(REGISTRY_SKILLS_PATH):
        for f in files:
            if f.endswith(".yaml"):
                path = os.path.join(root, f)
                with open(path, 'r', encoding='utf-8') as file:
                    try:
                        data = yaml.safe_load(file)
                        if data and data.get('id') == skill_id:
                            return data
                    except:
                        pass
    return None

def write_memory_record(target_dir, record_type, content, metadata):
    os.makedirs(target_dir, exist_ok=True)
    timestamp = datetime.now().strftime("%Y%md_%H%M%S")
    file_name = f"{record_type}_{timestamp}.md"
    file_path = os.path.join(target_dir, file_name)
    
    with open(file_path, "w", encoding="utf-8") as f:
        f.write("---\n")
        f.write(f"type: {record_type}\n")
        f.write(f"timestamp: {datetime.now().isoformat()}\n")
        f.write("tags:\n")
        
        # Add tags that dna_injector looks for
        if "agent_id" in metadata:
            f.write(f"  - {metadata['agent_id']}\n")
        if "keywords" in metadata:
            for kw in metadata["keywords"]:
                f.write(f"  - {kw.lower().replace(' ', '-')}\n")
        
        f.write("---\n\n")
        f.write(f"# Writeback Memory: {record_type.capitalize()}\n\n")
        f.write(content)
        f.write("\n")
        
    return file_path

def execute_writeback(skill_id, content, metadata=None):
    if metadata is None:
        metadata = {}
        
    skill_data = find_skill_file(skill_id)
    if not skill_data:
        print(f"[WRITEBACK ERROR] Skill '{skill_id}' not found in registry.")
        return False
        
    capture_config = skill_data.get("knowledge_capture", {})
    if not capture_config.get("writeback"):
        print(f"[WRITEBACK SKIP] Skill '{skill_id}' does not have writeback enabled.")
        return True
        
    target = capture_config.get("target", "wiki/_logs")
    
    # We write to the specified target directory
    path = write_memory_record(target, skill_id, content, metadata)
    print(f"[WRITEBACK SUCCESS] Experience captured to: {path}")
    return True

if __name__ == "__main__":
    if len(sys.argv) < 3:
        print("Usage: python3 wiki_writeback.py <skill_id> <content_string> [agent_id_tag] [keyword_tags...]")
    else:
        skill_id = sys.argv[1]
        content = sys.argv[2]
        metadata = {}
        if len(sys.argv) > 3:
            metadata["agent_id"] = sys.argv[3]
        if len(sys.argv) > 4:
            metadata["keywords"] = sys.argv[4:]
            
        execute_writeback(skill_id, content, metadata)
