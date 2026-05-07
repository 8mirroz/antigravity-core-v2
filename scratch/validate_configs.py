#!/usr/bin/env python3
"""Validate key config files for Antigravity Core."""

import yaml
import sys
from pathlib import Path

def validate_models_yaml(path):
    """Validate models.yaml."""
    print(f"\n🔍 Validating {path}")
    try:
        with open(path, 'r') as f:
            data = yaml.safe_load(f)
        
        errors = []
        if 'version' not in data:
            errors.append('Missing required root key: version')
        if 'models' not in data:
            errors.append('Missing required root key: models')
        
        for model_name, model_value in data.get('models', {}).items():
            if not isinstance(model_value, str):
                errors.append(f'Non-string value for model {model_name}')
        
        if errors:
            for e in errors:
                print(f'❌ {e}')
            return False
        else:
            print('✅ models.yaml schema validation passed')
            return True
    except Exception as e:
        print(f'❌ Error loading file: {e}')
        return False

def validate_governance_yaml(path):
    """Validate governance YAML."""
    print(f"\n🔍 Validating {path}")
    try:
        with open(path, 'r') as f:
            data = yaml.safe_load(f)
        
        errors = []
        if 'version' not in data:
            errors.append('Missing required root key: version')
        if 'hygiene' not in data:
            errors.append('Missing required root key: hygiene')
        if 'governance' not in data:
            errors.append('Missing required root key: governance')
        if 'validation' not in data:
            errors.append('Missing required root key: validation')
        
        if errors:
            for e in errors:
                print(f'❌ {e}')
            return False
        else:
            print('✅ repository_policy.yaml schema validation passed')
            return True
    except Exception as e:
        print(f'❌ Error loading file: {e}')
        return False

def main():
    repo_root = Path('/Users/user/antigravity-core')
    results = {}
    
    # Validate models.yaml
    results['models.yaml'] = validate_models_yaml(repo_root / 'configs/orchestrator/models.yaml')
    
    # Validate governance YAML
    results['governance'] = validate_governance_yaml(repo_root / 'configs/governance/repository_policy.yaml')
    
    # Summary
    print("\n" + "="*50)
    print("SUMMARY")
    print("="*50)
    for name, passed in results.items():
        status = "PASS" if passed else "FAIL"
        print(f"  {name}: {status}")
    
    return all(results.values())

if __name__ == '__main__':
    success = main()
    sys.exit(0 if success else 1)
