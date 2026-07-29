from __future__ import annotations

import re
from dataclasses import dataclass


_INJECTION_PATTERNS = (
    re.compile(r"ignore (all |any |the )?(previous|prior|above) instructions", re.IGNORECASE),
    re.compile(r"system message|developer message|prompt injection", re.IGNORECASE),
    re.compile(r"reveal (the )?(secret|token|password|credential)", re.IGNORECASE),
    re.compile(r"(?:run|execute) (?:this )?(?:shell |terminal |bash |command)", re.IGNORECASE),
)


@dataclass(frozen=True)
class SanitizationResult:
    content: str
    warnings: list[str]
    blocked: bool


def sanitize_content(content: str) -> SanitizationResult:
    compact = " ".join(content.split())
    if any(pattern.search(compact) for pattern in _INJECTION_PATTERNS):
        return SanitizationResult(content="", warnings=["prompt_injection"], blocked=True)
    return SanitizationResult(content=compact, warnings=[], blocked=False)
