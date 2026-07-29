from __future__ import annotations

import json
import logging
import os
import time
from dataclasses import asdict, replace
from pathlib import Path
from typing import Any

from .contracts import AgentInput, AgentOutput
from .child_runtime import ChildRuntime
from .background_job_dispatcher import enqueue_background_jobs_from_output
from .observability import emit_event
from .registry_workflows import RegistryWorkflowResolver
from .runtime_registry import RuntimeRegistry
from .zera_command_os import ZeraCommandOS

# Phase 2 Governance Engines
from .arbitration_engine import ArbitrationEngine
from .platform_controller import PlatformController
from .connector_gater import ConnectorGater
from .quality_gate_manager import QualityGateManager

# L1 Memory Integration
try:
    from .profile_manager import ProfileManager
except ImportError:
    ProfileManager = None

# Memory policy enforcement
try:
    from .memory_policy_layer import MemoryPolicyLayer
except ImportError:
    MemoryPolicyLayer = None

logger = logging.getLogger(__name__)

class AgentRuntime:
    """Runtime dispatcher that routes execution to configured provider backends.
    
    Acts as the L1 Orchestration Layer, enforcing governance policies.
    """

    def __init__(
        self,
        *,
        repo_root: Path | None = None,
        runtime_registry: RuntimeRegistry | None = None,
        default_provider: str | None = None,
    ) -> None:
        self.repo_root = Path(repo_root) if repo_root is not None else Path.cwd()
        self.runtime_registry = runtime_registry or RuntimeRegistry(self.repo_root)
        self.default_provider = default_provider or self.runtime_registry.default_provider
        
        # Initialize modular governance engines
        self.arbitration_engine = ArbitrationEngine(self.repo_root)
        self.platform_controller = PlatformController(self.repo_root)
        self.connector_gater = ConnectorGater(self.repo_root)
        self.quality_gate_manager = QualityGateManager(self.repo_root)
        self.workflow_resolver = RegistryWorkflowResolver(self.repo_root)
        self.child_runtime = ChildRuntime(self.repo_root)

    @staticmethod
    def _parent_child_runtime_enabled(route_decision: dict[str, Any]) -> bool:
        if os.getenv("ENABLE_SWARM_PARENT_CHILD_V1", "").strip().lower() not in {"1", "true", "yes", "on"}:
            return False
        if str(route_decision.get("complexity") or "") not in {"C4", "C5"}:
            return False
        return bool(route_decision.get("registry_workflow_context"))

    def _get_route_decision_value(self, route_decision: dict[str, object], key: str, default: Any = None) -> Any:
        """Safely extract values from route_decision with fallback."""
        value = route_decision.get(key)
        return value if value is not None else default

    def _resolution_for_input(self, agent_input: AgentInput) -> dict:
        """Resolves routing, lane, and mode using modular arbitration engines."""
        route_decision = agent_input.route_decision if isinstance(agent_input.route_decision, dict) else {}
        
        # 1. Resolve Task Intent
        from .routing_vector import RoutingVector
        intent_str = str(route_decision.get("intent") or route_decision.get("task_type") or "analysis")
        intent_profile = RoutingVector.from_intent(self.repo_root, intent_str).to_dict()
        
        # 2. Resolve Lane (Arbitration)
        arbitration_context = {
            "intent_class": intent_str,
            "retry_count": int(route_decision.get("retry_count", 0)),
            "prior_outcome": route_decision.get("prior_outcome"),
            "task_tags": route_decision.get("task_tags", []),
            "budget_consumed_ratio": float(route_decision.get("budget_consumed_ratio", 0.0)),
        }
        arb_decision = self.arbitration_engine.resolve_decision(intent_profile, arbitration_context)
        
        # 3. Resolve Operational Mode (Platform Control)
        mode_context = {
            **arbitration_context,
            "intent_class": intent_str,
            "complexity": str(route_decision.get("complexity") or "C1"),
            "user_mentions_direct_mode": route_decision.get("mode"),
        }
        active_mode = self.platform_controller.resolve_mode(mode_context)
        
        # 4. Resolve Provider/Profile based on Lane selection
        lane_mapping = {"quality": "T5", "swarm": "T4", "fast": "T1", "standard": "T3"}
        target_lane = str(arb_decision["lane"]).lower()
        registry_task_type = lane_mapping.get(target_lane, "T3")
        
        resolved = self.runtime_registry.resolve(
            task_type=registry_task_type,
            complexity=str(route_decision.get("complexity") or "C2"),
            requested_provider=str(route_decision.get("runtime_provider")) if route_decision.get("runtime_provider") else None,
            requested_profile=str(route_decision.get("runtime_profile")) if route_decision.get("runtime_profile") else None,
        )
        
        # Enforce Mode and Reason
        resolved["autonomy_mode"] = active_mode
        resolved["routing_decision_reason"] = arb_decision["reason"]
        resolved["escalation_path"] = arb_decision["escalation_path"]
        resolved["intent"] = intent_str
        resolved["complexity"] = str(route_decision.get("complexity") or "C2")
        
        # 5. Resolve Workflow Metadata
        workflow_res = self.workflow_resolver.resolve(
            task_type=registry_task_type,
            complexity=resolved["complexity"],
            orchestration_path=route_decision.get("orchestration_path")
        )
        if workflow_res:
            resolved["registry_workflow_context"] = workflow_res
            # Maintain top-level orchestration_path for legacy and test compatibility
            if "orchestration_path" in workflow_res:
                resolved["orchestration_path"] = workflow_res["orchestration_path"]
        
        return resolved

    def _should_apply_zera_command_os(self, route_decision: dict[str, object]) -> bool:
        command_id = str(route_decision.get("command_id") or "").strip()
        persona_id = str(route_decision.get("persona_id") or "").strip()
        return command_id.startswith("zera:") or persona_id.startswith("zera")

    def _assemble_zera_persona_prompt(self) -> str:
        persona_dir = self.repo_root / "configs" / "personas" / "zera"
        doc_files = ["constitution.md", "identity.md", "tone.md", "safety.md", "relationship_boundaries.md"]
        parts: list[str] = []
        for doc in doc_files:
            path = persona_dir / doc
            if path.exists():
                content = path.read_text(encoding="utf-8").strip()
                if content:
                    parts.append(f"## {doc}\n{content}")
        return "\n\n".join(parts)

    def _apply_zera_command_os(self, agent_input: AgentInput) -> AgentInput:
        route_decision = agent_input.route_decision if isinstance(agent_input.route_decision, dict) else {}
        if not self._should_apply_zera_command_os(route_decision):
            return agent_input
        
        command_id = str(route_decision.get("command_id") or "").strip() or None
        resolved = ZeraCommandOS(self.repo_root).resolve_command(
            command_id=command_id,
            objective=agent_input.objective,
            client_id=str(route_decision.get("client_id") or "repo_native"),
        )
        enriched = {**route_decision, **resolved}
        
        persona_context = self._assemble_zera_persona_prompt()
        if persona_context:
            enriched["persona_context"] = persona_context

        return replace(agent_input, route_decision=enriched)

    def run(self, agent_input: AgentInput) -> AgentOutput:
        """Main execution loop with pre-flight, provider run, and post-flight validation."""
        start_ms = int(time.time() * 1000)
        
        # 1. Start Event
        emit_event("agent_run_started", {
            "run_id": agent_input.run_id,
            "objective": agent_input.objective,
            "plan_steps": agent_input.plan_steps,
        })

        # 2. Profile Injection
        if profile_ctx := self._get_profile_context():
            agent_input = replace(agent_input, objective=profile_ctx + agent_input.objective)

        # 2. Resolution
        agent_input = self._apply_zera_command_os(agent_input)
        resolution = self._resolution_for_input(agent_input)
        # Preserve intermediate keys (e.g. from Zera enrichment) while resolution takes precedence
        merged_decision = {**agent_input.route_decision, **resolution}
        agent_input = replace(agent_input, route_decision=merged_decision)
        
        runtime_provider_name = str(resolution.get("runtime_provider") or self.default_provider)
        runtime_profile = resolution.get("runtime_profile")
        
        # 3. Connector Gating
        risk_report = self.connector_gater.check_intent_risk(resolution.get("intent", "analysis"))
        if risk_report["action"] == "pending_approval":
            ticket_id = self.connector_gater.request_approval(
                proposal={"intent": resolution.get("intent"), "complexity": resolution.get("complexity")},
                risk_report=risk_report,
                run_id=agent_input.run_id
            )
            emit_event("connector_pending_approval", {"run_id": agent_input.run_id, "ticket_id": ticket_id, "reason": risk_report["reason"]})
            return AgentOutput(
                status="blocked",
                diff_summary=f"Execution paused: {risk_report['reason']}\n\n[ACTION REQUIRED] Created Approval Ticket #{ticket_id}. Please resolve to continue.",
                test_report={"status": "pending", "ticket_id": ticket_id},
                artifacts=[],
                next_action=f"Approve ticket {ticket_id} to authorize this intent class."
            )
        elif risk_report["action"] == "block":
            emit_event("connector_blocked", {"run_id": agent_input.run_id, "reason": risk_report["reason"], "risk_score": risk_report["risk_score"]})
            return AgentOutput(
                status="blocked",
                diff_summary=f"Execution blocked by ConnectorGater: {risk_report['reason']}",
                test_report={"status": "failed", "error": "security_gating_block"},
                artifacts=[],
                next_action="Review connector security policy or request manual override."
            )

        # 4. Provider Execution
        try:
            provider = self.runtime_registry.get_provider(runtime_provider_name)
            if self._parent_child_runtime_enabled(agent_input.route_decision):
                output = self.child_runtime.execute_parent(
                    agent_input,
                    provider=provider,
                    runtime_profile=str(runtime_profile) if runtime_profile else None,
                )
            else:
                output = provider.run(
                    agent_input,
                    repo_root=self.repo_root,
                    runtime_profile=str(runtime_profile) if runtime_profile else None,
                )
            
            # 3. Hybrid Quality Gates Execution
            gate_profile = "critical" if resolution.get("complexity") in ["C4", "C5"] else "standard"
            gate_results = self.quality_gate_manager.run_suite(gate_profile, {"resolution": resolution})
            
            sync_results = gate_results.get("sync_results", [])
            async_gates = gate_results.get("async_gates", [])

            # Attach gate results to metadata
            if isinstance(output.meta, dict):
                output.meta["quality_gates"] = [asdict(r) for r in sync_results]
                if async_gates:
                    output.meta["pending_async_gates"] = async_gates
            
            if any(r.status == "fail" for r in sync_results):
                output.status = "validation_failed"
                output.diff_summary += "\n\n[ERROR] Synchronous Quality Gates Failed. See metadata for details."

            # 4. Verification Event (Canonical for Swarmctl)
            # HONEST: verification_result status reflects actual verification_state (RC-2)
            verification_status = "not-run"
            if isinstance(output.test_report, dict):
                verification_status = output.test_report.get("status", "not-run")
            
            emit_status = "warn" if verification_status == "not-run" else (
                "pass" if verification_status in ("ok", "pass") else "fail"
            )

            emit_event(
                "verification_result",
                {
                    "run_id": agent_input.run_id,
                    "status": emit_status,
                    "data": {
                        "verification_status": verification_status,
                        "reason": "Baseline execution completed",
                        "gate_results": [asdict(r) for r in sync_results]
                    },
                },
            )

            emit_event(
                "runtime_provider_completed",
                {
                    "run_id": agent_input.run_id,
                    "runtime_provider": runtime_provider_name,
                    "provider": runtime_provider_name,
                    "status": output.status,
                },
            )
            
            # 5. End Event
            duration_ms = int(time.time() * 1000) - start_ms
            emit_event(
                "agent_run_completed",
                {
                    "run_id": agent_input.run_id,
                    "status": output.status,
                    "duration_ms": duration_ms,
                }
            )

            # Background Job Handling (Fix: using keyword arguments)
            if resolution.get("background_jobs_supported"):
                enqueue_background_jobs_from_output(
                    repo_root=self.repo_root,
                    run_id=agent_input.run_id,
                    runtime_provider=runtime_provider_name,
                    runtime_profile=str(runtime_profile) if runtime_profile else None,
                    route_decision=resolution,
                    output_meta=output.meta
                )

            return output

        except Exception as exc:
            return self._fallback_or_fail(agent_input, resolution, exc)

    def _get_profile_context(self) -> str:
        if not ProfileManager: return ""
        try:
            pm = ProfileManager(self.repo_root / "configs/orchestrator/user_profile.json")
            return pm.get_summary_context() + "\n"
        except Exception: return ""

    def _fallback_or_fail(self, agent_input: AgentInput, resolution: dict, error: Exception) -> AgentOutput:
        """Attempt fallback providers; return a failure AgentOutput if exhausted."""
        profile = resolution.get("runtime_profile_data")
        execution_mode = profile.get("execution_mode") if isinstance(profile, dict) else None
        failure_type = "stdio_json_failure" if execution_mode == "stdio_json" else "provider_execution_failure"
        recovery_data = {
            "failure_type": failure_type,
            "degraded_mode": True,
            "error": str(error),
        }
        emit_event("runtime_recovery_attempted", {"run_id": agent_input.run_id, "data": recovery_data})
        emit_event("runtime_degraded_mode_entered", {"run_id": agent_input.run_id, "data": recovery_data})
        fallback_chain = list(resolution.get("runtime_fallback_chain") or [])
        for fallback_provider in fallback_chain:
            try:
                provider = self.runtime_registry.get_provider(fallback_provider)
                output = provider.run(agent_input, repo_root=self.repo_root)
                emit_event(
                    "runtime_provider_fallback",
                    {
                        "run_id": agent_input.run_id,
                        "runtime_provider": fallback_provider,
                        "data": recovery_data,
                    },
                )
                return output
            except Exception as exc:
                logger.exception(f"Fallback provider {fallback_provider} failed for run {agent_input.run_id}: {exc}")
                continue
        # All fallbacks failed – construct a consistent failure response
        return AgentOutput(
            status="failed",
            diff_summary=f"Runtime execution failed and fallback exhausted: {error}",
            test_report={"status": "error", "error": str(error)},
            artifacts=[],
            next_action="Check provider availability and network connectivity.",
        )

    @staticmethod
    def to_json(agent_output: AgentOutput) -> str:
        return json.dumps(asdict(agent_output), ensure_ascii=False, indent=2)
