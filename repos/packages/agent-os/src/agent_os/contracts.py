from __future__ import annotations

from dataclasses import asdict, dataclass, field
from typing import Any


@dataclass
class ModelRouteInput:
    task_type: str
    complexity: str
    token_budget: int
    cost_budget: float
    preferred_models: list[str] = field(default_factory=list)
    version: str = "2.0"


@dataclass
class ModelRouteOutput:
    task_type: str
    complexity: str
    model_tier: str
    primary_model: str
    fallback_chain: list[str]
    max_input_tokens: int
    max_output_tokens: int
    route_reason: str
    provider_topology: str
    routing_source: str = "legacy"
    orchestration_path: str | None = None
    telemetry: dict[str, Any] = field(default_factory=dict)
    runtime_provider: str | None = None
    runtime_profile: str | None = None
    channel: str | None = None
    persona_id: str | None = None
    memory_policy: str | None = None
    runtime_reason: str | None = None
    runtime_fallback_chain: list[str] = field(default_factory=list)
    autonomy_mode: str | None = None
    approval_policy: str | None = None
    background_profile: str | None = None
    scheduler_profile: str | None = None
    persona_version: str | None = None
    operator_visibility: str | None = None
    cost_budget_usd: float | None = None
    max_actions: int | None = None
    stop_token: str | None = None
    proof_required: bool | None = None
    source_tier: str | None = None
    requests_capability_promotion: bool | None = None
    source_tier_policy: dict[str, Any] = field(default_factory=dict)
    version: str = "2.0"

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


@dataclass
class AgentInput:
    run_id: str
    objective: str
    plan_steps: list[str]
    route_decision: dict[str, Any]
    parent_run_id: str | None = None
    stage_id: str | None = None
    child_context: dict[str, Any] = field(default_factory=dict)


@dataclass
class AgentOutput:
    status: str
    diff_summary: str
    test_report: dict[str, Any]
    artifacts: list[str]
    next_action: str
    response_text: str | None = None
    meta: dict[str, Any] = field(default_factory=dict)

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


@dataclass
class ToolInput:
    tool_name: str
    args: list[str]
    mode: str
    correlation_id: str


@dataclass
class ToolOutput:
    status: str
    stdout: str
    stderr: str
    artifacts: list[str]
    exit_code: int

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


@dataclass
class RetrieverInput:
    query: str
    sources: list[str]
    max_chunks: int
    freshness: str
    correlation_id: str | None = None


@dataclass
class RetrieverOutput:
    chunks: list[dict[str, Any]]
    citations: list[str]
    retrieval_ms: int

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


@dataclass
class MemoryStoreInput:
    op: str
    key: str
    payload: dict[str, Any]
    correlation_id: str | None = None
    options: dict[str, Any] = field(default_factory=dict)


@dataclass
class MemoryStoreOutput:
    result: dict[str, Any]
    memory_ids: list[str]
    confidence: float

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


@dataclass
class CodeEditorInput:
    repo_path: str
    target_files: list[str]
    edit_intent: str
    verify_commands: list[str]


@dataclass
class CodeEditorOutput:
    patch: str
    files_changed: list[str]
    verification: dict[str, Any]

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


# ── Typed Handoff Protocol Schemas ──────────────────────────────────────────

HANDOFF_SCHEMA_PLAN_V1 = "agent-os/handoff/plan/v1"
HANDOFF_SCHEMA_CHANGESET_V1 = "agent-os/handoff/changeset/v1"
HANDOFF_SCHEMA_INTEGRATION_V1 = "agent-os/handoff/integration/v1"
HANDOFF_SCHEMA_AUDIT_V1 = "agent-os/handoff/audit/v1"

STAGE_HANDOFF_SCHEMAS: dict[str, str] = {
    "plan": HANDOFF_SCHEMA_PLAN_V1,
    "sprint": HANDOFF_SCHEMA_CHANGESET_V1,
    "integrate": HANDOFF_SCHEMA_INTEGRATION_V1,
    "audit": HANDOFF_SCHEMA_AUDIT_V1,
}

REQUIRED_HANDOFF_FIELDS: dict[str, list[str]] = {
    HANDOFF_SCHEMA_PLAN_V1: [
        "schema",
        "objective",
        "assumptions",
        "tasks",
        "dependencies",
        "risk_register",
        "acceptance_criteria",
        "recommended_test_plan",
    ],
    HANDOFF_SCHEMA_CHANGESET_V1: [
        "schema",
        "base_sha",
        "result_sha",
        "changed_files",
        "commands_executed",
        "tests",
        "artifacts",
        "policy_attestation",
    ],
    HANDOFF_SCHEMA_INTEGRATION_V1: [
        "schema",
        "input_changesets",
        "conflicts",
        "resolution",
        "applied_commits",
        "integration_tests",
        "rollback_reference",
    ],
    HANDOFF_SCHEMA_AUDIT_V1: [
        "schema",
        "requirements_checked",
        "evidence",
        "violations",
        "security_findings",
        "regression_status",
        "release_recommendation",
    ],
}


def validate_handoff_contract(
    payload: dict[str, Any],
    *,
    expected_schema: str | None = None,
    stage_id: str | None = None,
) -> tuple[bool, str]:
    """Validate typed handoff contract schema, required fields, and semantic linkage."""
    if not isinstance(payload, dict):
        return False, "Handoff payload must be a JSON object"

    schema = str(payload.get("schema") or "").strip()
    if not schema:
        return False, "Handoff payload missing required 'schema' field"

    if expected_schema and schema != expected_schema:
        return False, f"Handoff schema mismatch: expected '{expected_schema}', got '{schema}'"

    if stage_id and stage_id in STAGE_HANDOFF_SCHEMAS:
        expected = STAGE_HANDOFF_SCHEMAS[stage_id]
        if schema != expected:
            return False, f"Handoff schema mismatch for stage '{stage_id}': expected '{expected}', got '{schema}'"

    req_fields = REQUIRED_HANDOFF_FIELDS.get(schema)
    if req_fields is None:
        return False, f"Unknown handoff schema '{schema}'"

    missing = [f for f in req_fields if f not in payload or payload[f] is None]
    if missing:
        return False, f"Handoff schema '{schema}' missing required fields: {', '.join(missing)}"

    return True, "valid"
