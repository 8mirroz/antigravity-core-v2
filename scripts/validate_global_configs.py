#!/usr/bin/env python3
"""Validate global config YAML files against schema contracts.

Extracted from CONFupdate_phase2 (2026-04-09) and relocated to scripts/
with corrected path resolution.
"""

import yaml
import os
import sys

# Resolve from repo root, not script location
REPO_ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))
CONFIG_DIR = os.path.join(REPO_ROOT, 'configs', 'global')

SCHEMA_DEF = {
    "connectors_registry.yaml": {
        "required_keys": ["connectors", "version"],
        "node_schema": {
            "type": str,
            "access": lambda x: x in ["read_only", "read_write"],
            "auth_strategy": str,
            "rate_limit": dict,
            "health_check_required": bool,
        },
    },
    "routing_policy.yaml": {
        "required_keys": ["routing", "version"],
        "node_schema": None,
    },
    "workflow_graphs.yaml": {
        "required_keys": ["workflows", "version"],
        "node_schema": {
            "intent_class": str,
            "tools": list,
            "steps": list,
            "on_failure": str,
            "quality_gates": list,
        },
    },
    "memory_policy.yaml": {
        "required_keys": ["memory_layers", "write_rules", "version"],
        "node_schema": None,
    },
    "quality_gates.yaml": {
        "required_keys": ["global_gates", "severity", "version"],
        "node_schema": None,
    },
    "observability.yaml": {
        "required_keys": ["track", "output", "version"],
        "node_schema": None,
    },
    "region_profiles.yaml": {
        "required_keys": ["profiles", "version"],
        "node_schema": None,
    },
    "platform_mode.yaml": {
        "required_keys": ["modes", "version"],
        "node_schema": None,
    },
    "identity_portability.yaml": {
        "required_keys": ["identity", "portability", "version"],
        "node_schema": None,
    },
}


class ConfigValidationError(Exception):
    pass


def load_yaml(filepath):
    """Load a YAML file safely."""
    with open(filepath, 'r') as f:
        return yaml.safe_load(f)


def deep_merge(base, override):
    """Deep merge two dicts. Override wins on conflict."""
    if isinstance(base, dict) and isinstance(override, dict):
        for k, v in override.items():
            if k in base:
                base[k] = deep_merge(base[k], v)
            else:
                base[k] = v
        return base
    return override


def validate_schema(file_key, data):
    """Validate a config file against its schema definition."""
    if file_key not in SCHEMA_DEF:
        return  # No explicit schema defined

    schema = SCHEMA_DEF[file_key]
    for rk in schema.get("required_keys", []):
        if rk not in data:
            raise ConfigValidationError(
                f"Missing required root key '{rk}' in {file_key}"
            )

    if file_key == "connectors_registry.yaml":
        for conn_name, conn_data in data.get("connectors", {}).items():
            for key, val_type in schema["node_schema"].items():
                if key not in conn_data:
                    raise ConfigValidationError(
                        f"Connector '{conn_name}' missing '{key}'"
                    )
                # Types like bool, str, int are callable but should be checked via isinstance
                if isinstance(val_type, type):
                    if not isinstance(conn_data[key], val_type):
                        raise ConfigValidationError(
                            f"Type mismatch for '{key}' in connector '{conn_name}': "
                            f"expected {val_type.__name__}, got {type(conn_data[key]).__name__}"
                        )
                elif callable(val_type):
                    if not val_type(conn_data[key]):
                        raise ConfigValidationError(
                            f"Invalid value for '{key}' in connector '{conn_name}'"
                        )


def validate_all():
    """Run validation against all global config files."""
    print("Running Global Config Validation...")
    print(f"Config directory: {CONFIG_DIR}")
    errors = []

    if not os.path.isdir(CONFIG_DIR):
        print(f"❌ Config directory not found: {CONFIG_DIR}")
        sys.exit(1)

    for filename in sorted(os.listdir(CONFIG_DIR)):
        if not filename.endswith('.yaml'):
            continue

        filepath = os.path.join(CONFIG_DIR, filename)
        try:
            data = load_yaml(filepath)
            if data is None:
                errors.append(f"❌ [{filename}] Empty or invalid YAML")
                continue

            # Check extension semantics
            if 'extends' in data and 'extension_semantics' not in data:
                errors.append(
                    f"⚠️  [{filename}] Uses 'extends' but lacks 'extension_semantics'"
                )

            validate_schema(filename, data)
            print(f"  ✅ {filename}")
        except ConfigValidationError as e:
            errors.append(f"❌ [{filename}] SCHEMA: {str(e)}")
        except yaml.YAMLError as e:
            errors.append(f"❌ [{filename}] YAML PARSE: {str(e)}")
        except Exception as e:
            errors.append(f"❌ [{filename}] FAIL: {str(e)}")

    if errors:
        print("\n--- ISSUES FOUND ---")
        for err in errors:
            print(f"  {err}")
        sys.exit(1)
    else:
        print("\n✅ All Global Configs Validated Successfully.")


if __name__ == "__main__":
    validate_all()
