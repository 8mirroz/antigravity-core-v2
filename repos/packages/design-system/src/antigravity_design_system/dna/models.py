"""Data models and type definitions for Two-layer Client Design DNA."""

from dataclasses import dataclass, field
from typing import Any, Dict, List, Optional, Literal


@dataclass
class SourceReference:
    type: str  # e.g., "brandbook", "website", "screenshot"
    reference: str


@dataclass
class BaselineDNA:
    version: str
    captured_at: str
    sha256: str
    sources: List[Dict[str, str]] = field(default_factory=list)
    tokens: Dict[str, Any] = field(default_factory=dict)
    visual_language: Dict[str, Any] = field(default_factory=dict)
    effects: Dict[str, Any] = field(default_factory=dict)
    components: Dict[str, Any] = field(default_factory=dict)

    def to_dict(self) -> Dict[str, Any]:
        return {
            "version": self.version,
            "captured_at": self.captured_at,
            "sha256": self.sha256,
            "sources": self.sources,
            "tokens": self.tokens,
            "visual_language": self.visual_language,
            "effects": self.effects,
            "components": self.components,
        }

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> "BaselineDNA":
        return cls(
            version=str(data.get("version", "1.0")),
            captured_at=str(data.get("captured_at", "")),
            sha256=str(data.get("sha256", "")),
            sources=data.get("sources", []),
            tokens=data.get("tokens", {}),
            visual_language=data.get("visual_language", {}),
            effects=data.get("effects", {}),
            components=data.get("components", {}),
        )


@dataclass
class FeedbackEvent:
    id: str
    timestamp: str
    author: str
    scope: str
    feedback: str
    evidence: Optional[str] = None

    def to_dict(self) -> Dict[str, Any]:
        return {
            "id": self.id,
            "timestamp": self.timestamp,
            "author": self.author,
            "scope": self.scope,
            "feedback": self.feedback,
            "evidence": self.evidence,
        }

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> "FeedbackEvent":
        return cls(
            id=str(data.get("id", "")),
            timestamp=str(data.get("timestamp", "")),
            author=str(data.get("author", "")),
            scope=str(data.get("scope", "")),
            feedback=str(data.get("feedback", "")),
            evidence=data.get("evidence"),
        )


@dataclass
class DecisionRecord:
    id: str
    timestamp: str
    status: Literal["proposed", "approved", "rejected"]
    author: str
    approver: Optional[str] = None
    scope: str = ""
    feedback_id: Optional[str] = None
    patch: Dict[str, Any] = field(default_factory=dict)
    supersedes: List[str] = field(default_factory=list)
    reason: Optional[str] = None

    def to_dict(self) -> Dict[str, Any]:
        return {
            "id": self.id,
            "timestamp": self.timestamp,
            "status": self.status,
            "author": self.author,
            "approver": self.approver,
            "scope": self.scope,
            "feedback_id": self.feedback_id,
            "patch": self.patch,
            "supersedes": self.supersedes,
            "reason": self.reason,
        }

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> "DecisionRecord":
        return cls(
            id=str(data.get("id", "")),
            timestamp=str(data.get("timestamp", "")),
            status=data.get("status", "proposed"),
            author=str(data.get("author", "")),
            approver=data.get("approver"),
            scope=str(data.get("scope", "")),
            feedback_id=data.get("feedback_id"),
            patch=data.get("patch", {}),
            supersedes=data.get("supersedes", []),
            reason=data.get("reason"),
        )


@dataclass
class EffectiveDNA:
    version: str
    built_at: str
    baseline_sha256: str
    approved_decisions: List[str] = field(default_factory=list)
    tokens: Dict[str, Any] = field(default_factory=dict)
    visual_language: Dict[str, Any] = field(default_factory=dict)
    effects: Dict[str, Any] = field(default_factory=dict)
    components: Dict[str, Any] = field(default_factory=dict)

    def to_dict(self) -> Dict[str, Any]:
        return {
            "version": self.version,
            "built_at": self.built_at,
            "baseline_sha256": self.baseline_sha256,
            "approved_decisions": self.approved_decisions,
            "tokens": self.tokens,
            "visual_language": self.visual_language,
            "effects": self.effects,
            "components": self.components,
        }

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> "EffectiveDNA":
        return cls(
            version=str(data.get("version", "1.0")),
            built_at=str(data.get("built_at", "")),
            baseline_sha256=str(data.get("baseline_sha256", "")),
            approved_decisions=data.get("approved_decisions", []),
            tokens=data.get("tokens", {}),
            visual_language=data.get("visual_language", {}),
            effects=data.get("effects", {}),
            components=data.get("components", {}),
        )


@dataclass
class ImplementationMapping:
    version: str
    code_paths: List[str] = field(default_factory=list)
    mappings: Dict[str, str] = field(default_factory=dict)  # token_path -> css_var

    def to_dict(self) -> Dict[str, Any]:
        return {
            "version": self.version,
            "code_paths": self.code_paths,
            "mappings": self.mappings,
        }

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> "ImplementationMapping":
        return cls(
            version=str(data.get("version", "1.0")),
            code_paths=data.get("code_paths", []),
            mappings=data.get("mappings", {}),
        )


@dataclass
class AuditFinding:
    type: Literal["mechanical", "judgment", "needs-review"]
    code: str
    path: str
    mapping: Optional[str]
    expected: Any
    actual: Any
    message: str

    def to_dict(self) -> Dict[str, Any]:
        return {
            "type": self.type,
            "code": self.code,
            "path": self.path,
            "mapping": self.mapping,
            "expected": self.expected,
            "actual": self.actual,
            "message": self.message,
        }


@dataclass
class AuditReport:
    status: Literal["pass", "warning", "error"]
    summary: Dict[str, int]
    findings: List[AuditFinding]

    def to_dict(self) -> Dict[str, Any]:
        return {
            "status": self.status,
            "summary": self.summary,
            "findings": [f.to_dict() for f in self.findings],
        }
