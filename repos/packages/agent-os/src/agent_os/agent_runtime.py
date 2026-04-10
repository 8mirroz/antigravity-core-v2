from __future__ import annotations

import json
from dataclasses import asdict, replace
from pathlib import Path

from .contracts import AgentInput, AgentOutput
from .background_job_dispatcher import enqueue_background_jobs_from_output
from .exceptions import RuntimeProviderExecutionError, RuntimeProviderUnavailableError
from .observability import emit_event
from .recovery import RecoveryState, RecoveryStateMachine, classify_failure, plan_recovery
from .registry_workflows import RegistryWorkflowResolver
from .runtime_registry import RuntimeRegistry
from .zera_command_os import ZeraCommandOS

# L1 Memory Integration
try:
    from .profile_manager import ProfileManager
except ImportError:
    ProfileManager = None


class AgentRuntime:
    """Runtime dispatcher that routes execution to configured provider backends."""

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

    def _resolution_for_input(self, agent_input: AgentInput) -> dict:
        route_decision = agent_input.route_decision if isinstance(agent_input.route_decision, dict) else {}
        requested_provider = route_decision.get("runtime_provider")
        requested_profile = route_decision.get("runtime_profile")
        task_type = str(route_decision.get("task_type") or "T3")
        complexity = str(route_decision.get("complexity") or "C2")
        return self.runtime_registry.resolve(
            task_type=task_type,
            complexity=complexity,
            requested_provider=str(requested_provider) if requested_provider else None,
            requested_profile=str(requested_profile) if requested_profile else None,
            source_tier=str(route_decision.get("source_tier") or "") or None,
            requests_capability_promotion=bool(route_decision.get("requests_capability_promotion", False)),
        )

    def _should_apply_zera_command_os(self, route_decision: dict[str, object]) -> bool:
        command_id = str(route_decision.get("command_id") or "").strip()
        persona_id = str(route_decision.get("persona_id") or "").strip()
        return command_id.startswith("zera:") or persona_id.startswith("zera")

    def _apply_zera_command_os(self, agent_input: AgentInput) -> AgentInput:
        route_decision = agent_input.route_decision if isinstance(agent_input.route_decision, dict) else {}
        if not self._should_apply_zera_command_os(route_decision):
            return agent_input
        command_registry = self.repo_root / "configs" / "tooling" / "zera_command_registry.yaml"
        client_profiles = self.repo_root / "configs" / "tooling" / "zera_client_profiles.yaml"
        if not command_registry.exists() or not client_profiles.exists():
            return agent_input

        client_id = str(route_decision.get("client_id") or "repo_native")
        command_id = str(route_decision.get("command_id") or "").strip() or None
        resolved = ZeraCommandOS(self.repo_root).resolve_command(
            command_id=command_id,
            objective=agent_input.objective,
            client_id=client_id,
        )
        enriched = dict(route_decision)
        enriched["client_id"] = client_id
        enriched["requested_command_id"] = resolved.get("requested_command_id") or command_id
        enriched["command_id"] = resolved["command_id"]
        enriched["command_decision_reason"] = resolved["decision_reason"]
        enriched["command_confidence"] = resolved["confidence"]
        enriched["command_degraded"] = bool(resolved.get("degraded"))
        enriched["command_degradation_reason"] = resolved.get("degradation_reason")
        enriched["mode"] = resolved["mode"]
        enriched["loop"] = resolved["loop"]
        enriched["candidate_class"] = resolved.get("candidate_class")
        enriched["workflow_type"] = resolved.get("workflow_type")
        enriched["action_class_expectation"] = resolved.get("action_class_expectation")
        enriched["tool_profile"] = resolved.get("tool_profile")
        enriched["approval_route"] = resolved.get("approval_route")
        enriched["rollback_path"] = resolved.get("rollback_path")
        enriched["risk_level"] = resolved.get("risk_level")
        emit_event(
            "zera_command_resolved",
            {
                "run_id": agent_input.run_id,
                "component": "agent",
                "status": "ok",
                "message": f"Zera command resolved: {resolved['command_id']}",
                "requested_command_id": enriched.get("requested_command_id"),
                "command_id": resolved["command_id"],
                "client_id": client_id,
                "loop": resolved["loop"],
                "candidate_class": resolved.get("candidate_class"),
                "workflow_type": resolved.get("workflow_type"),
                "decision": "degraded" if resolved.get("degraded") else "resolved",
                "rollback_path": resolved.get("rollback_path"),
                "approval_route": resolved.get("approval_route"),
                "risk_level": resolved.get("risk_level"),
                "target_layer": "agent_runtime_dispatch",
                "governance_impact": "none",
                "data": {
                    "decision_reason": resolved.get("decision_reason"),
                    "confidence": resolved.get("confidence"),
                    "degradation_reason": resolved.get("degradation_reason"),
                },
            },
        )
        return replace(agent_input, route_decision=enriched)

    def _registry_workflow_context_for_route(self, route_decision: dict[str, object]) -> dict[str, object] | None:
        task_type = str(route_decision.get("task_type") or "").strip()
        complexity = str(route_decision.get("complexity") or "").strip()
        if not task_type or not complexity:
            return None
        try:
            result = RegistryWorkflowResolver(self.repo_root).resolve(
                task_type=task_type,
                complexity=complexity,
                orchestration_path=str(route_decision.get("orchestration_path") or "").strip() or None,
            )
            if result is None:
                # Registry directory missing — emit warn event (audit finding RC-9)
                emit_event(
                    "runtime_workflow_missing",
                    {
                        "run_id": getattr(route_decision, "run_id", str(route_decision.get("run_id", ""))),
                        "component": "agent",
                        "status": "warn",
                        "task_type": task_type,
                        "complexity": complexity,
                        "message": f"Registry workflow resolution returned None for {task_type}/{complexity}",
                        "data": {"reason": "configs/registry/ may be missing or resolver failed"},
                    },
                )
            return result
        except Exception:
            emit_event(
                "runtime_workflow_missing",
                {
                    "run_id": str(route_decision.get("run_id", "")),
                    "component": "agent",
                    "status": "warn",
                    "task_type": task_type,
                    "complexity": complexity,
                    "message": f"Registry workflow resolution failed for {task_type}/{complexity}",
                    "data": {"reason": "exception during resolution"},
                },
            )
            return None

    def run(self, agent_input: AgentInput) -> AgentOutput:
        # Pre-flight: Auto-update catalog if needed
        catalog_update_status = "skipped"
        catalog_update_error = None
        try:
            import subprocess
            cataloger_path = self.repo_root / "scripts/re_catalog.py"
            if cataloger_path.exists():
                result = subprocess.run(
                    ["python3", str(cataloger_path)],
                    capture_output=True,
                    check=False,
                    timeout=30,
                )
                if result.returncode == 0:
                    catalog_update_status = "ok"
                else:
                    catalog_update_status = "failed"
                    catalog_update_error = result.stderr.decode("utf-8", errors="replace")[:500]
            else:
                catalog_update_status = "not_found"
        except subprocess.TimeoutExpired:
            catalog_update_status = "timeout"
            catalog_update_error = "Catalog update exceeded 30s timeout"
        except Exception as exc:
            catalog_update_status = "error"
            catalog_update_error = str(exc)[:500]

        emit_event(
            "catalog_update_result",
            {
                "run_id": agent_input.run_id,
                "component": "agent",
                "status": catalog_update_status if catalog_update_status == "ok" else "warn",
                "catalog_update_status": catalog_update_status,
                "message": f"Catalog update: {catalog_update_status}",
                "data": {"error": catalog_update_error} if catalog_update_error else {},
            },
        )

        # L1 Memory Injection
        profile_ctx = ""
        profile_injection_size = 0
        if ProfileManager:
            try:
                profile_path = self.repo_root / "configs/orchestrator/user_profile.json"
                pm = ProfileManager(profile_path)
                profile_ctx = pm.get_summary_context() + "\n"
                profile_injection_size = len(profile_ctx)
            except Exception: pass

        if profile_ctx:
            agent_input = replace(agent_input, objective=profile_ctx + agent_input.objective)

        # Context budget check — warn if profile injection is excessive
        CONTEXT_BUDGET_WARN_THRESHOLD = 4096  # 4KB warning threshold
        if profile_injection_size > CONTEXT_BUDGET_WARN_THRESHOLD:
            emit_event(
                "context_budget_warn",
                {
                    "run_id": agent_input.run_id,
                    "component": "agent",
                    "status": "warn",
                    "profile_context_size_bytes": profile_injection_size,
                    "threshold_bytes": CONTEXT_BUDGET_WARN_THRESHOLD,
                    "message": f"Profile context ({profile_injection_size} bytes) exceeds warning threshold ({CONTEXT_BUDGET_WARN_THRESHOLD} bytes)",
                },
            )

        emit_event(
            "profile_context_injected",
            {
                "run_id": agent_input.run_id,
                "component": "agent",
                "status": "ok" if profile_injection_size > 0 else "warn",
                "profile_context_size_bytes": profile_injection_size,
                "message": f"Profile context injected: {profile_injection_size} bytes" if profile_injection_size > 0 else "No profile context injected",
            },
        )

        agent_input = self._apply_zera_command_os(agent_input)

        resolution = self._resolution_for_input(agent_input)
        runtime_provider_name = str(resolution.get("runtime_provider") or self.default_provider)
        runtime_profile = resolution.get("runtime_profile")
        route_decision = agent_input.route_decision if isinstance(agent_input.route_decision, dict) else {}
        enriched_route_decision = dict(route_decision)
        registry_workflow_context = self._registry_workflow_context_for_route(enriched_route_decision)
        if registry_workflow_context is not None:
            enriched_route_decision["registry_workflow_context"] = registry_workflow_context
            enriched_route_decision["orchestration_path"] = (
                enriched_route_decision.get("orchestration_path")
                or registry_workflow_context.get("orchestration_path")
            )
        enriched_route_decision.setdefault("runtime_provider_requested", resolution.get("runtime_provider_requested"))
        enriched_route_decision["runtime_provider"] = runtime_provider_name
        enriched_route_decision["runtime_profile"] = runtime_profile
        enriched_route_decision["runtime_reason"] = resolution.get("runtime_reason")
        enriched_route_decision["runtime_fallback_chain"] = list(resolution.get("runtime_fallback_chain") or [])
        enriched_route_decision["runtime_profile_data"] = dict(resolution.get("runtime_profile_data") or {})
        enriched_route_decision["capabilities"] = list(resolution.get("capabilities") or [])
        enriched_route_decision["autonomy_level"] = resolution.get("autonomy_level")
        enriched_route_decision["background_jobs_supported"] = bool(resolution.get("background_jobs_supported", False))
        enriched_route_decision["approval_gates"] = list(resolution.get("approval_gates") or [])
        enriched_route_decision["resource_limits"] = dict(resolution.get("resource_limits") or {})
        enriched_route_decision["network_policy"] = resolution.get("network_policy")
        enriched_route_decision["max_chain_length"] = resolution.get("max_chain_length")
        enriched_route_decision["max_cost_usd_per_run"] = resolution.get("max_cost_usd_per_run")
        enriched_route_decision["stop_conditions"] = list(resolution.get("stop_conditions") or [])
        enriched_route_decision["autonomy_mode"] = resolution.get("autonomy_mode")
        enriched_route_decision["approval_policy"] = resolution.get("approval_policy")
        enriched_route_decision["background_profile"] = resolution.get("background_profile")
        enriched_route_decision["scheduler_profile"] = resolution.get("scheduler_profile")
        enriched_route_decision["persona_version"] = resolution.get("persona_version")
        enriched_route_decision["operator_visibility"] = resolution.get("operator_visibility")
        enriched_route_decision["cost_budget_usd"] = resolution.get("cost_budget_usd")
        enriched_route_decision["max_actions"] = resolution.get("max_actions")
        enriched_route_decision["stop_token"] = resolution.get("stop_token")
        enriched_route_decision["proof_required"] = resolution.get("proof_required")
        enriched_route_decision["source_tier"] = resolution.get("source_tier") or enriched_route_decision.get("source_tier")
        enriched_route_decision["requests_capability_promotion"] = bool(
            resolution.get("requests_capability_promotion", enriched_route_decision.get("requests_capability_promotion", False))
        )
        enriched_route_decision["source_tier_policy"] = dict(resolution.get("source_tier_policy") or {})
        normalized_input = replace(agent_input, route_decision=enriched_route_decision)
        source_tier_policy = enriched_route_decision.get("source_tier_policy") if isinstance(enriched_route_decision.get("source_tier_policy"), dict) else {}
        if source_tier_policy.get("blocked"):
            emit_event(
                "policy_violation_detected",
                {
                    "run_id": agent_input.run_id,
                    "component": "policy",
                    "status": "warn",
                    "task_type": enriched_route_decision.get("task_type"),
                    "complexity": enriched_route_decision.get("complexity"),
                    "message": str(source_tier_policy.get("reason") or "source tier policy blocked capability promotion"),
                    "runtime_provider": runtime_provider_name,
                    "data": {
                        "source_tier_policy": source_tier_policy,
                        "runtime_provider_requested": resolution.get("runtime_provider_requested"),
                        "runtime_provider_selected": runtime_provider_name,
                    },
                },
            )

        emit_event(
            "runtime_provider_selected",
            {
                "run_id": agent_input.run_id,
                "component": "agent",
                "status": "selected",
                "task_type": enriched_route_decision.get("task_type"),
                "complexity": enriched_route_decision.get("complexity"),
                "message": f"Runtime provider selected: {runtime_provider_name}",
                "runtime_provider": runtime_provider_name,
                "runtime_profile": runtime_profile,
                "persona_id": enriched_route_decision.get("persona_id"),
                "approval_policy": enriched_route_decision.get("approval_policy"),
                "autonomy_mode": enriched_route_decision.get("autonomy_mode"),
                "data": {
                    "runtime_provider_requested": resolution.get("runtime_provider_requested"),
                    "runtime_reason": resolution.get("runtime_reason"),
                    "capabilities": enriched_route_decision.get("capabilities"),
                    "background_profile": enriched_route_decision.get("background_profile"),
                    "scheduler_profile": enriched_route_decision.get("scheduler_profile"),
                    "network_policy": enriched_route_decision.get("network_policy"),
                    "max_actions": enriched_route_decision.get("max_actions"),
                    "cost_budget_usd": enriched_route_decision.get("cost_budget_usd"),
                    "proof_required": enriched_route_decision.get("proof_required"),
                    "source_tier_policy": enriched_route_decision.get("source_tier_policy"),
                },
            },
        )

        try:
            provider = self.runtime_registry.get_provider(runtime_provider_name)
            output = provider.run(
                normalized_input,
                repo_root=self.repo_root,
                runtime_profile=str(runtime_profile) if runtime_profile else None,
            )
            # Emit execution completed event with actual output state
            emit_event(
                "runtime_provider_completed",
                {
                    "run_id": agent_input.run_id,
                    "component": "agent",
                    "status": "executed",
                    "runtime_provider": runtime_provider_name,
                    "runtime_profile": runtime_profile,
                    "output_status": output.status,
                    "message": f"Runtime provider {runtime_provider_name} completed with status={output.status}",
                },
            )
            if enriched_route_decision.get("background_jobs_supported"):
                enqueue_background_jobs_from_output(
                    repo_root=self.repo_root,
                    run_id=agent_input.run_id,
                    runtime_provider=runtime_provider_name,
                    runtime_profile=str(runtime_profile) if runtime_profile else None,
                    route_decision=enriched_route_decision,
                    output_meta=output.meta if isinstance(output.meta, dict) else {},
                )
            return output
        except RuntimeProviderUnavailableError as exc:
            return self._fallback_or_fail(normalized_input, resolution, exc)
        except RuntimeProviderExecutionError as exc:
            return self._fallback_or_fail(normalized_input, resolution, exc)
        except Exception as exc:  # pragma: no cover - defensive fail-safe
            return self._fallback_or_fail(normalized_input, resolution, exc)

    def _fallback_or_fail(
        self,
        agent_input: AgentInput,
        resolution: dict,
        error: Exception,
    ) -> AgentOutput:
        recovery_fsm = RecoveryStateMachine(run_id=agent_input.run_id)
        for state, reason in (
            (RecoveryState.SPAWNING, "runtime_provider_selected"),
            (RecoveryState.PREFLIGHT, "runtime_provider_preflight_passed"),
            (RecoveryState.RUNNING, "runtime_provider_run_started"),
            (RecoveryState.RECOVERY_IN_PROGRESS, "runtime_provider_error_detected"),
        ):
            recovery_fsm.transition(state, reason=reason, data={"runtime_provider": str(resolution.get("runtime_provider") or "")})

        recovery = plan_recovery(
            classify_failure(str(error)),
            run_id=agent_input.run_id,
            runtime_provider=str(resolution.get("runtime_provider") or resolution.get("runtime_provider_requested") or "unknown"),
            message=str(error),
        )
        recovery_trace_data = {"recovery_trace": list(recovery_fsm.trace), "recovery_state": recovery_fsm.current.value}
        recovery_payload = dict(recovery.event_payload)
        recovery_data = dict(recovery_payload.get("data") or {})
        recovery_data.update(recovery_trace_data)
        recovery_payload["data"] = recovery_data
        emit_event("runtime_recovery_attempted", recovery_payload)
        if recovery.degraded_mode:
            recovery_fsm.transition(
                RecoveryState.DEGRADED,
                reason="degraded_mode_requested",
                data={"failure_type": recovery.failure_type.value},
            )
            emit_event(
                "runtime_degraded_mode_entered",
                {
                    "run_id": agent_input.run_id,
                    "component": "recovery",
                    "status": "warn",
                    "runtime_provider": resolution.get("runtime_provider"),
                    "runtime_profile": resolution.get("runtime_profile"),
                    "message": f"Runtime entered degraded mode due to {recovery.failure_type.value}",
                    "data": {
                        "failure_type": recovery.failure_type.value,
                        "attempted": recovery.attempted,
                        "recovered": recovery.recovered,
                        "next_action": recovery.next_action,
                        "recovery_state": recovery_fsm.current.value,
                        "recovery_trace": list(recovery_fsm.trace),
                    },
                },
            )

        fallback_chain = [str(x) for x in resolution.get("runtime_fallback_chain", []) if str(x).strip()]
        for fallback_provider in fallback_chain:
            try:
                provider = self.runtime_registry.get_provider(fallback_provider)
                emit_event(
                    "runtime_provider_fallback",
                    {
                        "run_id": agent_input.run_id,
                        "component": "agent",
                        "status": "warn",
                        "message": f"Fallback runtime provider selected: {fallback_provider}",
                        "runtime_provider_requested": resolution.get("runtime_provider_requested"),
                        "runtime_provider": fallback_provider,
                        "data": {
                            "reason": str(error),
                        "runtime_profile": resolution.get("runtime_profile"),
                        "recovery": {
                            "failure_type": recovery.failure_type.value,
                            "degraded_mode": recovery.degraded_mode,
                            "next_action": recovery.next_action,
                        },
                    },
                },
            )
                return provider.run(
                    agent_input,
                    repo_root=self.repo_root,
                    runtime_profile=str(resolution.get("runtime_profile") or ""),
                )
            except Exception:
                continue

        emit_event(
            "agent_run_failed",
            {
                "run_id": agent_input.run_id,
                "component": "agent",
                "status": "error",
                "message": "No available runtime provider could execute run",
                "runtime_provider_requested": resolution.get("runtime_provider_requested"),
                "runtime_provider": resolution.get("runtime_provider"),
                "data": {
                    "error": str(error),
                    "runtime_profile": resolution.get("runtime_profile"),
                },
            },
        )
        return AgentOutput(
            status="failed",
            diff_summary=f"Runtime execution failed: {error}",
            test_report={
                "status": "not-run",
                "details": "Runtime provider could not execute the task and fallback chain failed.",
            },
            artifacts=[],
            next_action="Check runtime provider configuration and enable a fallback runtime.",
        )

    @staticmethod
    def to_json(agent_output: AgentOutput) -> str:
        return json.dumps(asdict(agent_output), ensure_ascii=False, indent=2)
