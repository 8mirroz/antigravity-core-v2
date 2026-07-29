from __future__ import annotations

import json
import os
import tempfile
import unittest
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[4]
SRC = ROOT / "repos/packages/agent-os/src"
if str(SRC) not in os.sys.path:
    os.sys.path.insert(0, str(SRC))

from agent_os.agent_runtime import AgentRuntime
from agent_os.contracts import AgentInput
from agent_os.runtime_providers.agent_os_python import AgentOsPythonRuntimeProvider
from agent_os.runtime_providers.base import RuntimeProvider


class TestAgentRuntimeDispatch(unittest.TestCase):
    def _write_json(self, path: Path, payload: dict) -> None:
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(json.dumps(payload, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    def test_fallback_to_default_runtime_when_unknown_provider_requested(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            repo = Path(td)
            self._write_json(
                repo / "configs/tooling/runtime_providers.json",
                {
                    "default_provider": "agent_os_python",
                    "providers": {
                        "agent_os_python": {"enabled": True, "fallback_chain": []},
                    },
                    "routing_overrides": [],
                },
            )

            runtime = AgentRuntime(repo_root=repo)
            output = runtime.run(
                AgentInput(
                    run_id="run-fallback",
                    objective="test",
                    plan_steps=["execute"],
                    route_decision={
                        "task_type": "T7",
                        "complexity": "C2",
                        "runtime_provider": "unknown_provider",
                    },
                )
            )
            self.assertEqual(output.status, "completed")
            self.assertIn("agent_os_python accepted run context", output.diff_summary)

    def test_runtime_enriches_route_with_registry_workflow_context(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            repo = Path(td)
            self._write_json(
                repo / "configs/tooling/runtime_providers.json",
                {
                    "default_provider": "agent_os_python",
                    "providers": {"agent_os_python": {"enabled": True, "fallback_chain": []}},
                    "routing_overrides": [],
                },
            )
            (repo / "configs/orchestrator").mkdir(parents=True, exist_ok=True)
            (repo / "configs/orchestrator/router.yaml").write_text(
                """
version: "4.2"
routing:
  tiers:
    C4:
      name: "Complex"
      workflow: "configs/registry/workflows/path-swarm.yaml"
      ralph_loop:
        enabled: true
        iterations: 5
  handoff_safeguards:
    max_chain_depth: 2
    forbid_cycles: true
    require_contract: true
    contract_schema: "configs/registry/schemas/task.schema.yaml"
""".strip()
                + "\n",
                encoding="utf-8",
            )
            (repo / "configs/registry/workflows").mkdir(parents=True, exist_ok=True)
            (repo / "configs/registry/skills").mkdir(parents=True, exist_ok=True)
            (repo / "configs/registry/workflows/path-swarm.yaml").write_text(
                """
id: swarm-path-to-completion
name: Swarm Path (C4-C5)
handoff_skill: dynamic-handoff
iteration_skill: ralph-loop-execute
stages:
  - id: plan
    agent: architecture-systems-architect
""".strip()
                + "\n",
                encoding="utf-8",
            )
            (repo / "configs/registry/skills/dynamic-handoff.yaml").write_text(
                "id: dynamic-handoff\noutputs: [handoff_contract]\ncontract_fields: [objective]\n",
                encoding="utf-8",
            )
            (repo / "configs/registry/skills/ralph-loop-execute.yaml").write_text(
                "id: ralph-loop-execute\noutputs: [best_solution]\nverification_required: true\n",
                encoding="utf-8",
            )

            captured: dict[str, object] = {}

            class CapturingProvider(AgentOsPythonRuntimeProvider):
                def run(self, agent_input, *, repo_root, runtime_profile=None):
                    captured["route_decision"] = agent_input.route_decision
                    return super().run(agent_input, repo_root=repo_root, runtime_profile=runtime_profile)

            runtime = AgentRuntime(repo_root=repo)
            with patch.object(
                runtime,
                "runtime_registry",
                SimpleNamespace(
                    default_provider="agent_os_python",
                    resolve=lambda **_: {"runtime_provider": "agent_os_python", "runtime_fallback_chain": []},
                    get_provider=lambda _: CapturingProvider(),
                ),
            ):
                output = runtime.run(
                    AgentInput(
                        run_id="run-registry",
                        objective="complex task",
                        plan_steps=["execute"],
                        route_decision={"task_type": "T2", "complexity": "C4"},
                    )
                )

            self.assertEqual(output.status, "completed")
            route = captured["route_decision"]
            self.assertEqual(route["orchestration_path"], "Swarm Path")
            self.assertEqual(route["registry_workflow_context"]["workflow_id"], "swarm-path-to-completion")

    def test_feature_flag_runs_c4_workflow_as_parent_child_runtime(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            repo = Path(td)
            self._write_json(
                repo / "configs/tooling/runtime_providers.json",
                {"default_provider": "agent_os_python", "providers": {"agent_os_python": {"enabled": True, "fallback_chain": []}}},
            )
            (repo / "configs/orchestrator").mkdir(parents=True, exist_ok=True)
            (repo / "configs/orchestrator/router.yaml").write_text(
                "routing:\n  tiers:\n    C4:\n      workflow: configs/registry/workflows/path-swarm.yaml\n",
                encoding="utf-8",
            )
            (repo / "configs/registry/workflows").mkdir(parents=True, exist_ok=True)
            (repo / "configs/registry/workflows/path-swarm.yaml").write_text(
                "id: swarm\nstages:\n  - id: plan\n    agent: architect\n",
                encoding="utf-8",
            )
            runtime = AgentRuntime(repo_root=repo)
            old_flag = os.environ.get("ENABLE_SWARM_PARENT_CHILD_V1")
            os.environ["ENABLE_SWARM_PARENT_CHILD_V1"] = "true"
            try:
                output = runtime.run(
                    AgentInput(
                        run_id="parent-c4",
                        objective="plan a complex system",
                        plan_steps=["plan"],
                        route_decision={"task_type": "T4", "complexity": "C4"},
                    )
                )
            finally:
                if old_flag is None:
                    os.environ.pop("ENABLE_SWARM_PARENT_CHILD_V1", None)
                else:
                    os.environ["ENABLE_SWARM_PARENT_CHILD_V1"] = old_flag

            children = output.meta["parent_child_runtime"]["children"]
            # Under AER v6.0 Phase A semantics, missing required handoff blocks workflow execution
            self.assertEqual(output.status, "blocked")
            self.assertEqual(output.meta["parent_child_runtime"]["workflow_verdict"], "blocked")
            self.assertEqual(output.meta["parent_child_runtime"]["reason_code"], "REQUIRED_HANDOFF_MISSING")
            self.assertEqual(output.meta["parent_child_runtime"]["exit_code"], 3)
            self.assertEqual(len(children), 1)
            self.assertEqual(children[0]["child_id"], "parent-c4:plan")

    def test_runtime_enriches_zera_route_with_command_resolution(self) -> None:
        runtime = AgentRuntime(repo_root=ROOT)
        captured: dict[str, object] = {}

        class CapturingProvider(AgentOsPythonRuntimeProvider):
            def run(self, agent_input, *, repo_root, runtime_profile=None):
                captured["route_decision"] = agent_input.route_decision
                return super().run(agent_input, repo_root=repo_root, runtime_profile=runtime_profile)

        with patch.object(
            runtime,
            "runtime_registry",
            SimpleNamespace(
                default_provider="agent_os_python",
                resolve=lambda **_: {"runtime_provider": "agent_os_python", "runtime_fallback_chain": []},
                get_provider=lambda _: CapturingProvider(),
            ),
        ):
            output = runtime.run(
                AgentInput(
                    run_id="run-zera-command",
                    objective="Собери план развития",
                    plan_steps=["execute"],
                    route_decision={
                        "persona_id": "zera-v1",
                        "client_id": "repo_native",
                        "command_id": "zera:plan",
                        "task_type": "T3",
                        "complexity": "C2",
                    },
                )
            )

        self.assertEqual(output.status, "completed")
        route = captured["route_decision"]
        self.assertEqual(route["command_id"], "zera:plan")
        self.assertEqual(route["decision_reason"], "explicit_command")
        self.assertEqual(route["mode"], "plan")
        self.assertEqual(route["loop"], "capability")
        self.assertEqual(route["approval_route"], "allow_low_risk_after_eval")
        self.assertEqual(route["client_id"], "repo_native")

    def test_runtime_enriches_zera_route_with_gemini_degradation(self) -> None:
        runtime = AgentRuntime(repo_root=ROOT)
        captured: dict[str, object] = {}

        class CapturingProvider(AgentOsPythonRuntimeProvider):
            def run(self, agent_input, *, repo_root, runtime_profile=None):
                captured["route_decision"] = agent_input.route_decision
                return super().run(agent_input, repo_root=repo_root, runtime_profile=runtime_profile)

        with patch.object(
            runtime,
            "runtime_registry",
            SimpleNamespace(
                default_provider="agent_os_python",
                resolve=lambda **_: {"runtime_provider": "agent_os_python", "runtime_fallback_chain": []},
                get_provider=lambda _: CapturingProvider(),
            ),
        ):
            output = runtime.run(
                AgentInput(
                    run_id="run-zera-gemini",
                    objective="Запусти bounded capability evolution",
                    plan_steps=["execute"],
                    route_decision={
                        "persona_id": "zera-v1",
                        "client_id": "gemini",
                        "command_id": "zera:evolve-capability",
                        "task_type": "T3",
                        "complexity": "C2",
                    },
                )
            )

        self.assertEqual(output.status, "completed")
        route = captured["route_decision"]
        self.assertEqual(route["requested_command_id"], "zera:evolve-capability")
        self.assertEqual(route["command_id"], "zera:research")
        self.assertTrue(route["degraded"])
        self.assertIn("degrades to research-only mode", route["degradation_reason"])

    def test_runtime_dispatch_enqueues_background_jobs(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            repo = Path(td)
            (repo / "configs/tooling").mkdir(parents=True, exist_ok=True)
            (repo / "configs/tooling/background_jobs.yaml").write_text(
                "\n".join(
                    [
                        "scheduler_profiles:",
                        "  local-dev:",
                        "    cadence_policy: debug",
                        "jobs:",
                        "  harness_gardening:",
                        "    cadence_minutes: 60",
                        "    retry_limit: 1",
                        "    concurrency_limit: 1",
                        "    quiet_hours: \"00:00-00:00\"",
                        "    stop_condition: manual_stop",
                        "    escalation_rule: queue_review",
                        "    user_suppressible: false",
                        "    daily_cap: 1",
                        "    staleness_minutes: 1440",
                        "    budget_profile: \"operator-standard\"",
                    ]
                )
                + "\n",
                encoding="utf-8",
            )

            class FakeBgProvider(RuntimeProvider):
                name = "fake_bg"

                def run(self, agent_input, *, repo_root, runtime_profile=None):
                    return type("Out", (), {
                        "status": "completed",
                        "diff_summary": "fake provider completed",
                        "test_report": {"status": "not-run"},
                        "artifacts": [],
                        "next_action": "none",
                        "response_text": None,
                        "meta": {"selected_mode": "analysis", "background_jobs": ["harness_gardening"]},
                    })()

            runtime = AgentRuntime(repo_root=repo)
            with patch.object(
                runtime,
                "runtime_registry",
                SimpleNamespace(
                    default_provider="fake_bg",
                    resolve=lambda **_: {
                        "runtime_provider": "fake_bg",
                        "runtime_provider_requested": "fake_bg",
                        "runtime_reason": "forced",
                        "runtime_fallback_chain": [],
                        "runtime_profile_data": {},
                        "capabilities": ["background_jobs"],
                        "autonomy_level": "bounded_initiative",
                        "background_jobs_supported": True,
                        "approval_gates": [],
                        "resource_limits": {},
                        "network_policy": None,
                        "max_chain_length": 2,
                        "max_cost_usd_per_run": 0.02,
                        "stop_conditions": [],
                        "autonomy_mode": "bounded_initiative",
                        "approval_policy": "operator-standard",
                        "background_profile": "worker-maintenance",
                        "scheduler_profile": "local-dev",
                        "persona_version": "agent-os-v1",
                        "operator_visibility": "summary",
                        "cost_budget_usd": 0.02,
                        "max_actions": 2,
                        "stop_token": None,
                        "proof_required": True,
                        "source_tier_policy": {},
                    },
                    get_provider=lambda _: FakeBgProvider(),
                ),
            ):
                output = runtime.run(
                    AgentInput(
                        run_id="run-fake-bg",
                        objective="refresh harness",
                        plan_steps=["execute"],
                        route_decision={
                            "task_type": "T4",
                            "complexity": "C4",
                            "runtime_provider": "fake_bg",
                            "persona_id": "agent-os",
                        },
                    )
                )

            self.assertEqual(output.status, "completed")
            queue_path = repo / ".agent/runtime/background-jobs.json"
            payload = json.loads(queue_path.read_text(encoding="utf-8"))
            self.assertEqual(len(payload.get("queued", [])), 1)
            self.assertEqual(payload["queued"][0]["job_type"], "harness_gardening")

if __name__ == "__main__":
    unittest.main()
