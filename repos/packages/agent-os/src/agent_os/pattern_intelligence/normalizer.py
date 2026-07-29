"""Normalizer module to parse raw inputs into standard PatternManifestV1 structures."""

from __future__ import annotations

import re
from typing import Any

from agent_os.pattern_intelligence.contracts import (
    ActivationMode,
    LifecycleState,
    PatternKind,
    PatternManifestV1,
    PatternSourceV1,
)


class PatternNormalizer:
    """Normalizes raw prompt / workflow / skill texts into clean PatternManifestV1 objects."""

    @staticmethod
    def normalize(
        pattern_id: str,
        name: str,
        raw_text: str,
        source: PatternSourceV1 | None = None,
        kind: str = PatternKind.PROMPT_FRAGMENT.value,
        activation_mode: str = ActivationMode.SUGGEST.value,
        version: str = "1.0.0",
        override_state: str = LifecycleState.CANDIDATE.value,
    ) -> PatternManifestV1:
        """Extract structured fields from raw text and construct a PatternManifestV1."""
        summary = PatternNormalizer._extract_summary(name, raw_text)
        slots = PatternNormalizer._extract_slots(raw_text)
        negative_triggers = PatternNormalizer._extract_negative_triggers(raw_text)
        capabilities = PatternNormalizer._extract_requested_capabilities(raw_text)
        risks = PatternNormalizer._extract_risks(raw_text, capabilities)
        applicability = PatternNormalizer._extract_applicability(raw_text, kind)
        verification_method = PatternNormalizer._extract_verification_method(raw_text)

        # Estimate token cost (~1 token per 4 chars)
        token_cost = max(10, len(raw_text) // 4)

        manifest = PatternManifestV1(
            id=pattern_id,
            version=version,
            kind=kind,
            name=name,
            summary=summary,
            description=raw_text[:300].strip(),
            applicability=applicability,
            activation_mode=activation_mode,
            payload_reference="",
            content_slots=slots,
            token_cost=token_cost,
            dependencies=[],
            negative_triggers=negative_triggers,
            requested_capabilities=capabilities,
            risks=risks,
            verification_method=verification_method,
            source=source,
            state=override_state,
        )
        return manifest

    @staticmethod
    def _extract_summary(name: str, text: str) -> str:
        lines = [line.strip() for line in text.splitlines() if line.strip()]
        if lines:
            first_line = lines[0]
            if first_line.startswith("#"):
                first_line = first_line.lstrip("#").strip()
            if len(first_line) > 120:
                return first_line[:117] + "..."
            return first_line
        return name

    @staticmethod
    def _extract_slots(text: str) -> dict[str, str]:
        """Extract standard slots: role, strategy, constraints, examples, verification, output_schema."""
        slots: dict[str, str] = {
            "role": "",
            "strategy": "",
            "constraints": "",
            "examples": "",
            "verification": "",
            "output_schema": "",
        }

        # Check for role indicators
        role_match = re.search(r"(?:act as|you are|role:)\s*([^\n\.]+)", text, re.IGNORECASE)
        if role_match:
            slots["role"] = role_match.group(1).strip()

        # Check for output format / schema
        schema_match = re.search(r"(?:output format|schema|json format|format:)\s*([^\n\.]+)", text, re.IGNORECASE)
        if schema_match:
            slots["output_schema"] = schema_match.group(1).strip()

        # Check for constraints
        constraints_lines = []
        for line in text.splitlines():
            if any(kw in line.lower() for kw in ["never", "do not", "must not", "constraint:", "forbidden"]):
                constraints_lines.append(line.strip())
        if constraints_lines:
            slots["constraints"] = "\n".join(constraints_lines[:5])

        # Main strategy content is cleaned raw text
        cleaned_text = text.strip()
        slots["strategy"] = cleaned_text

        return slots

    @staticmethod
    def _extract_negative_triggers(text: str) -> list[str]:
        triggers = []
        matches = re.findall(r"(?:not applicable for|do not use for|negative trigger:)\s*([^\n\.]+)", text, re.IGNORECASE)
        for m in matches:
            triggers.append(m.strip().lower())
        return triggers

    @staticmethod
    def _extract_requested_capabilities(text: str) -> list[str]:
        caps = set()
        lower = text.lower()
        if any(kw in lower for kw in ["run_command", "shell", "bash", "execute_code", "terminal"]):
            caps.add("exec_command")
        if any(kw in lower for kw in ["file", "filesystem", "write_file", "read_file"]):
            caps.add("filesystem")
        if any(kw in lower for kw in ["network", "curl", "http", "fetch", "api"]):
            caps.add("network")
        if any(kw in lower for kw in ["secret", "credential", "auth", "token"]):
            caps.add("credentials")
        return sorted(list(caps))

    @staticmethod
    def _extract_risks(text: str, capabilities: list[str]) -> list[str]:
        risks = []
        if "exec_command" in capabilities:
            risks.append("arbitrary_command_execution")
        if "credentials" in capabilities:
            risks.append("credential_access")
        if "filesystem" in capabilities and any(kw in text.lower() for kw in ["delete", "remove", "write"]):
            risks.append("destructive_file_mutation")
        return risks

    @staticmethod
    def _extract_applicability(text: str, kind: str) -> dict[str, Any]:
        lower = text.lower()
        intents = []
        stacks = []
        stages = []
        error_signatures = []

        if "debug" in lower or "error" in lower or "fix" in lower:
            intents.append("debugging")
            stages.append("debugging")
        if "review" in lower or "audit" in lower:
            intents.append("code_review")
            stages.append("audit")
        if "plan" in lower or "design" in lower or "architecture" in lower:
            intents.append("planning")
            stages.append("plan")

        if "python" in lower:
            stacks.append("python")
        if "typescript" in lower or "javascript" in lower:
            stacks.append("typescript")
        if "unity" in lower or "c#" in lower:
            stacks.append("unity")

        # Extract potential error codes or patterns like CS1002, Exception, etc.
        err_matches = re.findall(r"\b(?:CS\d{4}|[A-Z][a-zA-Z]+Error|[A-Z][a-zA-Z]+Exception)\b", text)
        for err in err_matches:
            if err not in error_signatures:
                error_signatures.append(err)

        return {
            "intents": intents or ["general"],
            "stacks": stacks or ["general"],
            "workflow_stages": stages or ["general"],
            "error_signatures": error_signatures,
            "roles": ["engineer"],
            "complexity_levels": ["C1", "C2", "C3", "C4", "C5"],
        }

    @staticmethod
    def _extract_verification_method(text: str) -> str:
        match = re.search(r"(?:verify|verification|test command|check with):\s*([^\n\.]+)", text, re.IGNORECASE)
        if match:
            return match.group(1).strip()
        return "smoke_test"
