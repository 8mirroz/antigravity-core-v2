"""Context Compiler to transform PatternActivationBundle into structured ContextPatch."""

from __future__ import annotations

from typing import Any

from agent_os.pattern_intelligence.contracts import (
    ActivationMode,
    ContextPatch,
    PatternActivationBundle,
    PatternManifestV1,
)


class PatternContextCompiler:
    """Compiles active pattern bundles into slotted context patches within strict token budgets."""

    DEFAULT_MAX_PATTERN_TOKENS = 4000
    DEFAULT_INPUT_BUDGET_PERCENT = 0.15

    @classmethod
    def compile(
        cls,
        bundle: PatternActivationBundle,
        available_input_budget: int = 30000,
    ) -> ContextPatch:
        """Compile activation bundle into ContextPatch adhering to token budget limit."""
        if bundle.pattern_status != "active" or not bundle.primary:
            return ContextPatch(slots={}, token_count=0, activated_patterns=[], status=bundle.pattern_status)

        max_tokens = min(
            cls.DEFAULT_MAX_PATTERN_TOKENS,
            int(available_input_budget * cls.DEFAULT_INPUT_BUDGET_PERCENT),
        )

        slots: dict[str, str] = {
            "role": "",
            "strategy": "",
            "constraints": "",
            "examples": "",
            "verification": "",
            "output_schema": "",
        }

        activated_ids = []
        accumulated_tokens = 0

        # Primary pattern
        patterns_to_compile: list[tuple[PatternManifestV1, str]] = []
        if bundle.primary:
            patterns_to_compile.append((bundle.primary, bundle.primary.activation_mode))

        # Include alternate if compose/suggest and under budget
        if bundle.alternate and bundle.alternate.activation_mode in [ActivationMode.COMPOSE.value, ActivationMode.SUGGEST.value]:
            patterns_to_compile.append((bundle.alternate, bundle.alternate.activation_mode))

        for manifest, mode in patterns_to_compile:
            if mode == ActivationMode.SUGGEST.value:
                # Suggest mode does not inject text into system prompt slots
                continue

            manifest_tokens = manifest.token_cost
            if accumulated_tokens + manifest_tokens > max_tokens and mode != ActivationMode.ENFORCE.value:
                # Exceeds budget and not mandatory enforce mode
                continue

            cls._merge_slots(slots, manifest.content_slots)
            accumulated_tokens += manifest_tokens
            activated_ids.append(manifest.id)

        return ContextPatch(
            slots=slots,
            token_count=accumulated_tokens,
            activated_patterns=activated_ids,
            status="active" if activated_ids else "no_pattern_match",
        )

    @staticmethod
    def _merge_slots(target: dict[str, str], incoming: dict[str, str]) -> None:
        for slot_key in ["role", "strategy", "constraints", "examples", "verification", "output_schema"]:
            val = incoming.get(slot_key, "").strip()
            if not val:
                continue
            if not target[slot_key]:
                target[slot_key] = val
            else:
                if val not in target[slot_key]:
                    target[slot_key] += f"\n\n---\n{val}"
