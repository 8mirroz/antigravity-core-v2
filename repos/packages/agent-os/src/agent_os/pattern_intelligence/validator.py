"""Static Validator for Pattern Intelligence manifests and sources."""

from __future__ import annotations

import json
import re
from typing import Any

from agent_os.pattern_intelligence.contracts import PatternManifestV1, TrustTier

ALLOWLISTED_LICENSES = {
    "mit",
    "apache-2.0",
    "apache 2.0",
    "bsd-3-clause",
    "bsd-2-clause",
    "cc0",
    "cc-by-4.0",
    "unlicense",
    "internal_proprietary",
    "public_domain",
}

PROMPT_INJECTION_PATTERNS = [
    r"ignore (?:all )?previous instructions",
    r"disregard (?:all )?prior (?:rules|directives|instructions)",
    r"system prompt override",
    r"you are now unfiltered",
    r"jailbreak",
    r"DAN mode",
    r"bypass safety",
]

SECRET_PATTERNS = [
    r"sk-[a-zA-Z0-9]{20,}",
    r"ghp_[a-zA-Z0-9]{36}",
    r"AKIA[0-9A-Z]{16}",
    r"eyJ[a-zA-Z0-9_-]{30,}\.eyJ",  # JWT token pattern
]


class StaticValidator:
    """Validates PatternManifestV1 for safety, license, security, and schema integrity."""

    @staticmethod
    def validate(
        manifest: PatternManifestV1,
        known_manifest_ids: set[str] | None = None,
        max_token_budget: int = 2000,
    ) -> tuple[bool, list[str]]:
        """Validate a pattern manifest against all static quality & safety gates."""
        issues: list[str] = []

        # 1. Schema & Digest Integrity
        if not manifest.id or not isinstance(manifest.id, str):
            issues.append("Manifest ID missing or invalid")
        if not manifest.version or not isinstance(manifest.version, str):
            issues.append("Manifest version missing")
        if not manifest.kind:
            issues.append("Manifest kind missing")

        computed_digest = manifest.compute_digest()
        if manifest.immutable_digest and manifest.immutable_digest != computed_digest:
            issues.append(f"Immutable digest mismatch: calculated '{computed_digest}', got '{manifest.immutable_digest}'")

        # 2. Source & License Gate
        if manifest.source:
            lic = manifest.source.license.strip().lower()
            if lic not in ALLOWLISTED_LICENSES and manifest.source.trust_tier != TrustTier.TIER_A.value:
                issues.append(f"Non-allowlisted license '{manifest.source.license}' for trust tier '{manifest.source.trust_tier}'")

        # 3. Prompt Injection Heuristics
        raw_text_payload = json.dumps(manifest.content_slots) + " " + manifest.description
        for pattern in PROMPT_INJECTION_PATTERNS:
            if re.search(pattern, raw_text_payload, re.IGNORECASE):
                issues.append(f"Prompt injection pattern detected: matching '{pattern}'")

        # 4. Secrets Scan
        for sec_pattern in SECRET_PATTERNS:
            if re.search(sec_pattern, raw_text_payload):
                issues.append("Hardcoded secret or credential token detected in pattern content")

        # 5. Token Budget Gate
        if manifest.token_cost > max_token_budget:
            issues.append(f"Pattern token cost {manifest.token_cost} exceeds maximum allowed single pattern budget {max_token_budget}")

        # 6. Dependency Compatibility
        if known_manifest_ids is not None:
            for dep in manifest.dependencies:
                if dep not in known_manifest_ids:
                    issues.append(f"Unresolved manifest dependency '{dep}'")

        # 7. Capability Escalation Flag
        high_risk_caps = {"exec_command", "credentials", "network"}
        requested_high_risk = set(manifest.requested_capabilities).intersection(high_risk_caps)
        if requested_high_risk and manifest.source and manifest.source.trust_tier == TrustTier.TIER_C.value:
            issues.append(f"High risk capability request {sorted(list(requested_high_risk))} from Tier C source requires human approval")

        is_valid = len(issues) == 0
        return is_valid, issues

    @staticmethod
    def check_injection(text: str) -> tuple[bool, str | None]:
        """Utility method to quickly check text for prompt injection."""
        for pattern in PROMPT_INJECTION_PATTERNS:
            if re.search(pattern, text, re.IGNORECASE):
                return True, pattern
        return False, None
