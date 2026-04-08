from __future__ import annotations

import json
from dataclasses import asdict, replace
from pathlib import Path

from .contracts import AgentInput, AgentOutput
from .exceptions import RuntimeProviderExecutionError, RuntimeProviderUnavailableError
from .observability import emit_event
from .recovery import RecoveryState, RecoveryStateMachine, classify_failure, plan_recovery
from .registry_workflows import RegistryWorkflowResolver
from .runtime_registry import RuntimeRegistry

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

    def _registry_workflow_context_for_route(self, route_decision: dict[str, object]) -> dict[str, object] | None:
        task_type = str(route_decision.get("task_type") or "").strip()
        complexity = str(route_decision.get("complexity") or "").strip()
        if not task_type or not complexity:
            return None
        try:
            return RegistryWorkflowResolver(self.repo_root).resolve(
                task_type=task_type,
                complexity=complexity,
                orchestration_path=str(route_decision.get("orchestration_path") or "").strip() or None,
            )
        except Exception:
            return None

    def run(self, agent_input: AgentInput) -> AgentOutput:
        # Pre-flight: Auto-update catalog if needed
        try:
            import subprocess
            cataloger_path = self.repo_root / "scripts/re_catalog.py"
            if cataloger_path.exists():
                subprocess.run(["python3", str(cataloger_path)], capture_output=True, check=False)
        except Exception: pass

        # L1 Memory Injection
        profile_ctx = ""
        if ProfileManager:
            try:
                # Resolve profile path relative to repo root if possible
                profile_path = self.repo_root / "configs/orchestrator/user_profile.json"
                pm = ProfileManager(profile_path)
                profile_ctx = pm.get_summary_context() + "\n"
            except Exception: pass

        if profile_ctx:
            agent_input = replace(agent_input, objective=profile_ctx + agent_input.objective)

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
                "status": "ok",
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
            return provider.run(
                normalized_input,
                repo_root=self.repo_root,
                runtime_profile=str(runtime_profile) if runtime_profile else None,
            )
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
