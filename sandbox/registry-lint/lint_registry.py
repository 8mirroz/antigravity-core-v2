import os
import yaml
import re
import sys

REGISTRY_BASE = "configs/registry"
SCHEMAS_BASE = "configs/schemas"

def load_yaml(file_path):
    try:
        with open(file_path, 'r', encoding='utf-8') as f:
            return yaml.safe_load(f)
    except Exception as e:
        print(f"[ERROR] Invalid YAML in {file_path}: {e}")
        return None

def validate_agent(file_path):
    with open(file_path, 'r', encoding='utf-8') as f:
        content = f.read()
    
    match = re.search(r'^---\s*\n(.*?)\n---', content, re.DOTALL)
    if not match:
        print(f"[ERROR] Agent {file_path} missing valid YAML frontmatter")
        return False
    
    try:
        data = yaml.safe_load(match.group(1))
        required_fields = ['name', 'description']
        for field in required_fields:
            if field not in data:
                print(f"[ERROR] Agent {file_path} missing required field: {field}")
                return False
        return True
    except yaml.YAMLError as e:
        print(f"[ERROR] Invalid YAML frontmatter in {file_path}: {e}")
        return False

def validate_workflow(file_path):
    data = load_yaml(file_path)
    if not data: return False
    
    required = ['id', 'name', 'version', 'entry_agent', 'stages', 'completion_criteria']
    for req in required:
        if req not in data:
            print(f"[ERROR] Workflow {file_path} missing field: {req}")
            return False
            
    if not isinstance(data.get('stages'), list):
        print(f"[ERROR] Workflow {file_path} 'stages' must be a list")
        return False
        
    return True

def validate_skill(file_path):
    data = load_yaml(file_path)
    if not data: return False
    
    required_fields = ['id', 'name', 'version']
    for field in required_fields:
        if field not in data:
            print(f"[ERROR] Skill {file_path} missing field: {field}")
            return False
    return True

def main():
    print("=== Antigravity Registry Linter ===")
    errors = 0
    
    # 1. Validate Workflows
    wf_dir = os.path.join(REGISTRY_BASE, "workflows")
    if os.path.exists(wf_dir):
        for f in os.listdir(wf_dir):
            if f.endswith(".yaml"):
                if not validate_workflow(os.path.join(wf_dir, f)):
                    errors += 1
                    
    # 2. Validate Skills
    sk_dir = os.path.join(REGISTRY_BASE, "skills")
    for root, _, files in os.walk(sk_dir):
        for f in files:
            if f.endswith(".yaml"):
                if not validate_skill(os.path.join(root, f)):
                    errors += 1
                    
    # 3. Validate Agents
    ag_dir = os.path.join(REGISTRY_BASE, "agents")
    for root, _, files in os.walk(ag_dir):
        for f in files:
            if f.endswith(".md"):
                if not validate_agent(os.path.join(root, f)):
                    errors += 1
                    
    if errors == 0:
        print("[SUCCESS] All registry structural validations passed!")
        sys.exit(0)
    else:
        print(f"[FAILED] Found {errors} validation errors.")
        sys.exit(1)

if __name__ == "__main__":
    main()
