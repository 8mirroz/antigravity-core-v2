from __future__ import annotations

from dataclasses import dataclass


@dataclass
class RiskAssessment:
    action_type: str
    risk_class: str
    requires_gate: bool
    reason: str

    def to_dict(self) -> dict[str, str | bool]:
        return {
            "action_type": self.action_type,
            "risk_class": self.risk_class,
            "requires_gate": self.requires_gate,
            "reason": self.reason,
        }


class RiskClassifier:
    """Keyword-based risk classifier for initiative proposals and tool intents."""

    _KEYWORDS = {
        "financial": ("finance", "payment", "invest", "trade", "wallet", "defi", "buy", "sell"),
        "destructive": ("delete", "destroy", "remove", "drop", "wipe", "format"),
        "privacy_sensitive": ("contact", "private", "secret", "token", "credential", "pii", "export"),
        "irreversible": ("publish", "send", "transfer", "commit", "deploy", "merge"),
        "external": ("email", "message", "call", "contact", "post", "outreach", "notify"),
    }

    def classify(self, action_type: str, *, approval_gates: list[str] | None = None) -> RiskAssessment:
        normalized = str(action_type or "unknown").strip().lower()
        matched = "low_risk"
        for risk_class, tokens in self._KEYWORDS.items():
            if any(token in normalized for token in tokens):
                matched = risk_class
                break
        gate_names = {str(item).strip().lower() for item in (approval_gates or []) if str(item).strip()}
        requires_gate = matched in gate_names or normalized in gate_names
        reason = f"Action '{normalized}' classified as '{matched}'"
        if requires_gate:
            reason += " and intersects provider approval gates"
        return RiskAssessment(
            action_type=normalized,
            risk_class=matched,
            requires_gate=requires_gate,
            reason=reason,
        )
