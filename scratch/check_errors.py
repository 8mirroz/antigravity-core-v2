import json
import subprocess

def get_errors(file_path):
    # This is a placeholder since I can't actually call the IDE's diagnostic engine
    # But I can check if the file exists and is valid YAML
    try:
        import yaml
        with open(file_path, 'r') as f:
            yaml.safe_load(f)
        return "Valid YAML"
    except Exception as e:
        return str(e)

print(get_errors('configs/orchestrator/role_contracts/architect.yaml'))
print(get_errors('configs/orchestrator/role_contracts/engineer.yaml'))
