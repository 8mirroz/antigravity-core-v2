#!/usr/bin/env python3
"""Validate global config YAML files against schema contracts.

Extracted from CONFupdate_phase2 (2026-04-09) and relocated to scripts/
with corrected path resolution.
"""

import yaml
import os
import sys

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


def validate_all():
    """Run validation against all global and orchestrator config files."""
    print("Running Repository Config Validation...")
    errors = []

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
                    # Note: master policy and entry points skip if they use components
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

    if errors:
        print("\n--- ISSUES FOUND ---")
        for err in errors:
            print(f"  {err}")
        sys.exit(1)
    else:
        print("\n✅ All Global Configs Validated Successfully.")


if __name__ == "__main__":
    validate_all()
