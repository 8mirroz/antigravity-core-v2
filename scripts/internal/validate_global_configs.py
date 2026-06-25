#!/usr/bin/env python3
"""Validate global config YAML files against schema contracts.

Extracted from CONFupdate_phase2 (2026-04-09) and relocated to scripts/
with corrected path resolution.
"""

import yaml
import os
import sys
from pathlib import Path

# Resolve from repo root, not script location
REPO_ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
CONFIG_DIRS = {
    "global": os.path.join(REPO_ROOT, 'configs', 'global'),
    "orchestrator": os.path.join(REPO_ROOT, 'configs', 'orchestrator'),
}

SCHEMA_DEF = {
    # GATE SUITE (L1)
    "quality_gates.yaml": { "required_keys": ["artifact_mapping", "tier_overrides", "policy_id", "version"] },
    "gate_catalog.yaml": { "required_keys": ["gates", "catalog_id", "version"] },
    "gate_runtime_rules.yaml": { "required_keys": ["execution_model", "severity_mapping", "control_flow", "rules_id", "version"] },
    "gate_audit_schema.yaml": { "required_keys": ["audit_record_definition", "validation_rules", "schema_id", "version"] },

    # MEMORY SUITE (L1)
    "memory_policy.yaml": { "required_keys": ["components", "memory_layers", "retrieval_policy", "version"] },
    "memory_catalog.yaml": { "required_keys": ["memory_record_contract", "version"] },
    "memory_lifecycle.yaml": { "required_keys": ["promotion_pipeline", "retention_policy", "version"] },
    "memory_audit_schema.yaml": { "required_keys": ["audit_log_contract", "metrics_definitions", "version"] },

    # ROUTING SUITE (L1)
    "routing_policy.yaml": { "required_keys": ["components", "system_role", "strategy_priority", "version"] },
    "routing_intent_catalog.yaml": { "required_keys": ["intent_profiles", "routing_profiles", "version"] },
    "routing_arbitration_rules.yaml": { "required_keys": ["arbitration_logic", "escalation_path", "version"] },
    "routing_audit_schema.yaml": { "required_keys": ["routing_audit_contract", "metrics_definitions", "version"] },
    "workflow_graphs.yaml": { "required_keys": ["workflows", "version"] },

    # PLATFORM SUITE (L1)
    "platform_mode.yaml": { "required_keys": ["components", "system_role", "default_mode", "version"] },
    "platform_modes_catalog.yaml": { "required_keys": ["modes", "version"] },
    "platform_arbitration_rules.yaml": { "required_keys": ["arbitration_logic", "fallback_logic", "version"] },

    # IDENTITY SUITE (L1)
    "identity_portability.yaml": { "required_keys": ["components", "system_role", "user_identity", "version"] },
    "identity_profile_contract.yaml": { "required_keys": ["profile_schema", "portability_protocol", "version"] },

    # CONNECTOR SUITE (L1)
    "connectors_registry.yaml": { "required_keys": ["components", "system_role", "usage_mode", "version"] },
    "connector_capability_registry.yaml": { "required_keys": ["connectors", "categories", "version"] },
    "connector_risk_policy.yaml": { "required_keys": ["scoring_formula", "thresholds", "gating_rules", "version"] },

    # OBSERVABILITY SUITE (L1)
    "observability.yaml": { "required_keys": ["components", "system_role", "tracing", "version"] },
    "metrics_telemetry_catalog.yaml": { "required_keys": ["telemetry_domains", "kpi_targets", "version"] },
    "slo_alert_rules.yaml": { "required_keys": ["service_level_objectives", "alert_runtime_rules", "version"] },

    # REMAINING GLOBAL CONFIGS
    "region_profiles.yaml": { "required_keys": ["profiles", "version"] },
}


class ConfigValidationError(Exception):
    pass


def load_yaml(filepath):
    """Load a YAML file safely."""
    with open(filepath, 'r') as f:
        return yaml.safe_load(f)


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


def validate_memory_connectivity():
    """Verify that the unified vault is reachable and correctly configured."""
    print("\nChecking Memory Connectivity...")
    vault_path_env = os.getenv("VAULT_PATH")
    if not vault_path_env:
        print("  ⚠️  VAULT_PATH not set in environment (using default logic).")
    
    # Check symlink in repo root
    symlink_path = os.path.join(REPO_ROOT, "vault")
    if os.path.islink(symlink_path):
        target = os.readlink(symlink_path)
        print(f"  ✅ Symlink 'vault' exists -> {target}")
    else:
        print("  ❌ Symlink 'vault' missing in repo root!")
        return False

    # Check actual path accessibility
    actual_path = Path(vault_path_env if vault_path_env else target).expanduser()
    if actual_path.exists():
        print(f"  ✅ Unified Vault reachable at: {actual_path}")
    else:
        print(f"  ❌ Unified Vault NOT reachable at: {actual_path}")
        return False
    
    return True
def validate_memory_maturity():
    """Verify memory maturity (pollution ratio) is within targets."""
    print("\nChecking Memory Maturity (Audit)...")
    
    # We dynamically load the audit script to avoid duplicating logic
    try:
        sys.path.insert(0, os.path.join(REPO_ROOT, "scripts", "obsidian"))
        import vault_maturity_audit

        vault_path = Path(
            os.getenv("VAULT_PATH", "~/antigravity-vault")
        ).expanduser()
        audit_results = vault_maturity_audit.run_audit(vault_path)
        
        pollution_ratio = audit_results.get("pollution_ratio", 0)
        target_ratio = audit_results.get("target_pollution_ratio", 0.07)
        
        print(f"  Pollution Ratio: {pollution_ratio:.2%} (Target: < {target_ratio:.2%})")
        
        if pollution_ratio > 0.10: # Hard block at 10%
             print("  ❌ Memory Pollution exceeds CRITICAL threshold (10%)!")
             return False
        elif pollution_ratio > target_ratio:
             print(f"  ⚠️  Memory Pollution exceeds target ({target_ratio:.2%}), but below critical.")
        else:
             print("  ✅ Memory Maturity check passed.")
        
        return True
    except Exception as e:
        print(f"  ❌ Memory Maturity audit failed to run: {e}")
        return False




def validate_all():
    """Run validation against all global and orchestrator config files."""
    print("Running Repository Config Validation...")
    errors = []

    # 1. Config Schema Validation
    for dir_name, dir_path in CONFIG_DIRS.items():
        print(f"Checking {dir_name} directory: {dir_path}")
        if not os.path.isdir(dir_path):
            print(f"❌ {dir_name.capitalize()} directory not found: {dir_path}")
            errors.append(f"Directory not found: {dir_path}")
            continue

        for filename in sorted(os.listdir(dir_path)):
            if not filename.endswith('.yaml'):
                continue

            # Special case: ignore legacy files subsumed by modular suites
            if filename == "integration_scoring.yaml":
                print(f"  ⏭️  {filename} (Subsumed by Connector Suite)")
                continue

            filepath = os.path.join(dir_path, filename)
            try:
                data = load_yaml(filepath)
                if data is None:
                    errors.append(f"❌ [{filename}] Empty or invalid YAML")
                    continue

                # Check extension semantics
                if 'extends' in data and 'extension_semantics' not in data:
                    if 'components' not in data:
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

    # 2. Memory Connectivity Validation
    if not validate_memory_connectivity():
        errors.append("❌ [MEMORY] Connectivity check failed")

    # 3. Memory Maturity Validation
    if not validate_memory_maturity():
        errors.append("❌ [MEMORY] Maturity check failed (Critical Pollution > 10%)")

    if errors:
        print("\n--- ISSUES FOUND ---")
        for err in errors:
            print(f"  {err}")
        sys.exit(1)
    else:
        print("\n✅ All Global Configs and Memory Paths Validated Successfully.")


if __name__ == "__main__":
    validate_all()
