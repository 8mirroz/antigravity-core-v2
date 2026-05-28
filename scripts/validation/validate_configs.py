import os
import json
import yaml
import jsonschema
from pathlib import Path
import sys

def load_json(filepath):
    with open(filepath, 'r') as f:
        return json.load(f)

def load_yaml(filepath):
    with open(filepath, 'r') as f:
        return yaml.safe_load(f)

def validate_configs():
    print("Running Runtime Configs Validator...")
    base_dir = Path(__file__).resolve().parent.parent.parent
    schemas_dir = base_dir / 'configs' / 'schemas'
    
    mappings = [
        ('project_pack.schema.json', base_dir / 'project-packs'),
        ('agent_role.schema.json', base_dir / 'configs' / 'agents'),
    ]
    
    errors = 0
    for schema_file, target_path in mappings:
        schema_path = schemas_dir / schema_file
        if not schema_path.exists():
            print(f"⚠️ Schema not found: {schema_path}")
            continue
            
        schema = load_json(schema_path)
        
        if target_path.exists():
            if target_path.is_file() and target_path.suffix in ['.yaml', '.yml']:
                yamls = [target_path]
            else:
                yamls = list(target_path.rglob('*.yaml')) + list(target_path.rglob('*.yml'))
                
            for yaml_file in yamls:
                if yaml_file.name.startswith('.') or 'AGENTS' in yaml_file.name or yaml_file.name == 'role_to_repo_map.yaml' or yaml_file.name == 'remediation-agent.yaml':
                    continue
                if target_path.name == 'project-packs' and yaml_file.name not in ['pack_manifest.yaml', 'pack.yaml']:
                    continue
                try:
                    data = load_yaml(yaml_file)
                    if data is None:
                        continue # Empty file
                    jsonschema.validate(instance=data, schema=schema)
                    print(f"✅ Validated {yaml_file.relative_to(base_dir)}")
                except jsonschema.exceptions.ValidationError as e:
                    print(f"❌ Validation error in {yaml_file.relative_to(base_dir)}:\n  {e.message}")
                    errors += 1
                except Exception as e:
                    print(f"❌ Failed to process {yaml_file.relative_to(base_dir)}: {e}")
                    errors += 1
    
    if errors > 0:
        print(f"\nFailed with {errors} errors.")
        sys.exit(1)
    else:
        print("\nAll runtime configs are valid.")
        sys.exit(0)

if __name__ == "__main__":
    validate_configs()
