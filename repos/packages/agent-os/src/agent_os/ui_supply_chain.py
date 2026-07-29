"""Fail-closed validation for the canonical UI supply-chain registry."""
from __future__ import annotations

import json
from pathlib import Path
from typing import Any

import yaml

REQUIRED = (
    "configs/policies/ui-supply-chain.yaml", "configs/policies/component-license-policy.yaml",
    "configs/policies/external-provider-policy.yaml", "configs/schemas/ui-component-manifest.schema.json",
    "configs/schemas/app-spec-ui.schema.json", "configs/schemas/ui-visual-review.schema.json",
    "configs/registry/ui/sources.yaml", "configs/registry/ui/components.yaml",
)

def _load(path: Path) -> Any:
    return json.loads(path.read_text()) if path.suffix == ".json" else yaml.safe_load(path.read_text())

def validate_ui_supply_chain(root: Path) -> dict[str, Any]:
    errors: list[str] = []
    for relative in REQUIRED:
        if not (root / relative).is_file():
            errors.append(f"missing required contract: {relative}")
    if errors:
        return {"valid": False, "errors": errors, "manifests": 0}
    registry = _load(root / "configs/registry/ui/components.yaml") or {}
    policy = _load(root / "configs/policies/ui-supply-chain.yaml") or {}
    allowed_sources = {item["id"] for item in (_load(root / "configs/registry/ui/sources.yaml") or {}).get("sources", [])}
    manifests = list((root / "repos/packages/ui-registry/manifests").glob("*.json"))
    component_ids: set[str] = set()
    registered = {item.get("id"): item for item in registry.get("components", [])}
    for manifest_path in manifests:
        try:
            manifest = _load(manifest_path)
        except (json.JSONDecodeError, OSError) as exc:
            errors.append(f"invalid manifest {manifest_path}: {exc}")
            continue
        component_id = manifest.get("component_id")
        if component_id in component_ids:
            errors.append(f"duplicate component_id: {component_id}")
        component_ids.add(component_id)
        if component_id not in registered:
            errors.append(f"manifest is not registered: {component_id}")
        source = manifest.get("source_registry")
        if source != "internal" and source not in allowed_sources:
            errors.append(f"unallowlisted source_registry for {component_id}: {source}")
        provenance = manifest.get("provenance") or {}
        digest = str(provenance.get("content_sha256") or "")
        commit = str(provenance.get("upstream_commit") or "")
        if source != "internal" and manifest.get("status") != "BLOCKED" and (len(digest) != 71 or len(commit) < 40):
            errors.append(f"invalid provenance content_sha256 or upstream_commit for {component_id}")
        validation = manifest.get("validation") or {}
        if validation.get("network_calls") is not False:
            errors.append(f"network_calls must be false for {component_id}")
        if manifest.get("status") == "APPROVED":
            if not manifest.get("human_approval"):
                errors.append(f"human_approval required for APPROVED component {component_id}")
            if validation.get("token_coverage", 0) < policy["quality_gates"]["token_coverage_minimum"]:
                errors.append(f"token coverage below policy for {component_id}")
            if any(validation.get(key) != "PASSED" for key in ("a11y", "typecheck", "unit_tests")):
                errors.append(f"incomplete validation for APPROVED component {component_id}")
    for component in registry.get("components", []):
        if component.get("id") not in component_ids:
            errors.append(f"registered component has no manifest: {component.get('id')}")
    return {"valid": not errors, "errors": errors, "manifests": len(manifests)}
