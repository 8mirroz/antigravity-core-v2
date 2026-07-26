from __future__ import annotations

import os
import subprocess
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[4]
SRC = ROOT / "repos/packages/agent-os/src"
if str(SRC) not in os.sys.path:
    os.sys.path.insert(0, str(SRC))

from agent_os.child_runtime import ChildRuntime, ChildTaskSpec, ChildTaskState
from agent_os.contracts import AgentInput, AgentOutput
from agent_os.runtime_providers.base import RuntimeProvider


class RecordingProvider(RuntimeProvider):
    name = "recording"

    def __init__(self) -> None:
        self.calls: list[AgentInput] = []

    def run(self, agent_input, *, repo_root, runtime_profile=None):
        self.calls.append(agent_input)
        return AgentOutput(
            status="completed",
            diff_summary=f"completed {agent_input.stage_id}",
            test_report={"status": "pass"},
            artifacts=[],
            next_action="none",
            meta={},
        )


class TestChildRuntime(unittest.TestCase):
    def test_parent_with_no_resolved_stages_is_blocked(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            runtime = ChildRuntime(Path(td))
            parent = AgentInput(
                run_id="parent-empty",
                objective="run workflow",
                plan_steps=[],
                route_decision={},
            )

            output = runtime.execute_parent(parent, provider=RecordingProvider(), runtime_profile=None)

            self.assertEqual(output.status, "blocked")
            self.assertIn("no child stages", output.diff_summary)

    def test_child_policy_can_only_narrow_parent_capabilities(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            runtime = ChildRuntime(Path(td))
            spec = ChildTaskSpec(
                child_id="child-plan",
                parent_run_id="parent-1",
                stage_id="plan",
                role="architect",
                mode="explore",
                objective="plan safely",
                context_packet={},
                parent_tool_allowlist=["memory_read", "workspace_write"],
                parent_mcp_profiles=["core", "payments"],
                depth=1,
            )

            policy = runtime.resolve_policy(spec)

            self.assertEqual(policy.tool_allowlist, ["memory_read"])
            self.assertEqual(policy.mcp_profiles, ["core"])
            self.assertEqual(policy.workspace_policy, "read_only")

    def test_nested_children_are_rejected_at_depth_one(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            runtime = ChildRuntime(Path(td))
            spec = ChildTaskSpec(
                child_id="child-nested",
                parent_run_id="parent-1",
                stage_id="audit",
                role="reviewer",
                mode="review",
                objective="attempt nested work",
                context_packet={},
                parent_tool_allowlist=["memory_read"],
                parent_mcp_profiles=["core"],
                depth=2,
            )

            result = runtime.execute_spec(spec, provider=RecordingProvider())

            self.assertEqual(result.status, ChildTaskState.BLOCKED.value)
            self.assertIn("max_depth=1", result.summary)

    def test_resume_reuses_the_persisted_child_session(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            runtime = ChildRuntime(Path(td))
            provider = RecordingProvider()
            spec = ChildTaskSpec(
                child_id="child-resume",
                parent_run_id="parent-1",
                stage_id="plan",
                role="architect",
                mode="explore",
                objective="produce plan",
                context_packet={},
                parent_tool_allowlist=["memory_read"],
                parent_mcp_profiles=["core"],
                depth=1,
            )

            first = runtime.execute_spec(spec, provider=provider)
            second = runtime.execute_spec(spec, provider=provider)

            self.assertFalse(first.resumed)
            self.assertTrue(second.resumed)
            self.assertEqual(first.resume_token, second.resume_token)
            self.assertEqual(len(provider.calls), 1)
            self.assertTrue((Path(td) / ".agent/runtime/child-tasks.json").exists())

    def test_parent_runtime_issues_worktree_leases_for_worker_stages(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            repo = Path(td)
            subprocess.run(["git", "init", "-q", str(repo)], check=True)
            subprocess.run(["git", "-C", str(repo), "config", "user.email", "tests@example.invalid"], check=True)
            subprocess.run(["git", "-C", str(repo), "config", "user.name", "Tests"], check=True)
            (repo / "README.md").write_text("seed\n", encoding="utf-8")
            subprocess.run(["git", "-C", str(repo), "add", "README.md"], check=True)
            subprocess.run(["git", "-C", str(repo), "commit", "-qm", "seed"], check=True)
            runtime = ChildRuntime(repo)
            provider = RecordingProvider()
            parent = AgentInput(
                run_id="parent-1",
                objective="build feature",
                plan_steps=["implement"],
                route_decision={},
            )
            runtime.specs_for_parent = lambda _: [
                ChildTaskSpec(
                    child_id="child-worker",
                    parent_run_id="parent-1",
                    stage_id="sprint",
                    role="builder",
                    mode="worker",
                    objective="build feature",
                    context_packet={"plan_steps": ["implement"], "route": {}},
                    parent_tool_allowlist=["workspace_read", "workspace_write", "tool_execution"],
                    parent_mcp_profiles=["core", "workspace"],
                    depth=1,
                )
            ]

            output = runtime.execute_parent(parent, provider=provider, runtime_profile=None)

            child = output.meta["parent_child_runtime"]["children"][0]
            self.assertEqual(output.status, "completed")
            self.assertEqual(len(provider.calls), 1)
            self.assertTrue(Path(child["workspace_path"]).is_dir())
            self.assertEqual(provider.calls[0].route_decision["workspace_policy"], "isolated_worktree")


if __name__ == "__main__":
    unittest.main()
