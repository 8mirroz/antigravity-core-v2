#!/usr/bin/env python3
"""
Router Schema Validator
Usage: validate_router_schema.py [--router-path <path>] [--schema-path <path>]

Validates router.yaml against router_schema.yaml and checks cross-references
"""

import sys
import yaml
import json
import argparse
import jsonschema
from pathlib import Path

def load_yaml(path):
    with open(path, 'r') as f:
        return yaml.safe_load(f)

def validate_router(router_path, schema_path):
    """Validate router.yaml against schema"""
    print(f"🔍 Validating {router_path} against {schema_path}")
    
    # Load files
    try:
        router = load_yaml(router_path)
        schema = load_yaml(schema_path)
    except Exception as e:
        print(f"❌ Failed to load files: {e}")
        return False
    
    # Validate against schema
    try:
        jsonschema.validate(router, schema)
        print("✅ Schema validation passed")
        return True
    except jsonschema.ValidationError as e:
        print(f"❌ Schema validation failed:")
        print(f"   Path: {e.path}")
        print(f"   Error: {e.message}")
        return False
    except Exception as e:
        print(f"❌ Validation error: {e}")
        return False

def check_cross_references(router):
    """Check cross-references within router.yaml"""
    print("🔗 Checking cross-references...")
    errors = []
    
    # Check model references exist in fallback chains
    tiers = router.get('routing', {}).get('tiers', {})
    for tier_name, tier_config in tiers.items():
        models = tier_config.get('fallback_chain', [])
        if not models:
            errors.append(f"Tier {tier_name}: fallback_chain is empty")
    
    # Check runtime references
    known_runtimes = {'agent_os_python'}
    for tier_name, tier_config in tiers.items():
        runtime = tier_config.get('runtime')
        if runtime not in known_runtimes:
            errors.append(f"Tier {tier_name}: unknown runtime '{runtime}'")
    
    if errors:
        for error in errors:
            print(f"❌ {error}")
        return False
    else:
        print("✅ Cross-references OK")
        return True

def main():
    parser = argparse.ArgumentParser(description='Validate router.yaml')
    parser.add_argument('--router-path', 
                       default='../configs/orchestrator/router.yaml',
                       help='Path to router.yaml')
    parser.add_argument('--schema-path',
                       default='../configs/registry/schemas/router_schema.yaml',
                       help='Path to router_schema.yaml')
    
    args = parser.parse_args()
    
    router_path = Path(args.router_path)
    schema_path = Path(args.schema_path)
    
    if not router_path.exists():
        print(f"❌ Router file not found: {router_path}")
        sys.exit(1)
    
    if not schema_path.exists():
        print(f"❌ Schema file not found: {schema_path}")
        sys.exit(1)
    
    # Run validation
    schema_ok = validate_router(router_path, schema_path)
    cross_ok = check_cross_references(load_yaml(router_path))
    
    if schema_ok and cross_ok:
        print("🎉 Router validation passed!")
        sys.exit(0)
    else:
        print("💥 Router validation failed!")
        sys.exit(1)

if __name__ == "__main__":
    main()