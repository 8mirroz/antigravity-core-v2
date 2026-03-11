from __future__ import annotations

import io
import json
import os
import sys
import tempfile
import unittest
from contextlib import redirect_stdout
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[4]
SCRIPTS = ROOT / "repos/packages/agent-os/scripts"
if str(SCRIPTS) not in sys.path:
    sys.path.insert(0, str(SCRIPTS))

import swarmctl


class TestSwarmctlGovernanceCli(unittest.TestCase):
    def _write_trace(self, path: Path, rows: list[dict]) -> None:
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text("\n".join(json.dumps(row) for row in rows) + "\n", encoding="utf-8")

    def test_scorecard_and_rollout_gate_pass(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            repo = Path(td)
            trace = repo / "logs/agent_traces.jsonl"
            rows = [
                {"ts": "2026-03-11T00:00:00+00:00", "run_id": "run-1", "event_type": "runtime_provider_fallback", "level": "warn", "component": "agent", "status": "warn", "data": {}},
                {"ts": "2026-03-11T00:00:01+00:00", "run_id": "run-1", "event_type": "background_job_started", "level": "info", "component": "agent", "status": "ok", "data": {}},
                {"ts": "2026-03-11T00:00:02+00:00", "run_id": "run-1", "event_type": "background_job_completed", "level": "info", "component": "agent", "status": "completed", "data": {}},
                {"ts": "2026-03-11T00:00:03+00:00", "run_id": "run-1", "event_type": "stop_signal_received", "level": "warn", "component": "policy", "status": "warn", "data": {}},
                {"ts": "2026-03-11T00:00:04+00:00", "run_id": "run-1", "event_type": "stop_signal_honored", "level": "info", "component": "policy", "status": "completed", "data": {}},
                {"ts": "2026-03-11T00:00:05+00:00", "run_id": "run-1", "event_type": "proof_of_action_recorded", "level": "info", "component": "agent", "status": "ok", "data": {}},
                {
                    "ts": "2026-03-11T00:00:06+00:00",
                    "run_id": "run-1",
                    "event_type": "self_reflection_written",
                    "level": "info",
                    "component": "eval",
                    "status": "ok",
                    "data": {"schema_name": "zera_reflection_improvement_protocol", "schema_version": "2026-03-11"},
                },
            ]
            self._write_trace(trace, rows)

            with patch.object(swarmctl, "_repo_root", return_value=repo), patch.dict(
                os.environ, {"AGENT_OS_TRACE_FILE": str(trace)}, clear=False
            ):
                out_scorecard = io.StringIO()
                with redirect_stdout(out_scorecard):
                    rc_scorecard = swarmctl.cmd_scorecard(SimpleNamespace(profile="wave1", strict=True, dimensions=False))
                self.assertEqual(rc_scorecard, 0)
                scorecard_payload = json.loads(out_scorecard.getvalue())
                self.assertEqual(scorecard_payload["overall"], "pass")

                out_rollout = io.StringIO()
                with redirect_stdout(out_rollout):
                    rc_rollout = swarmctl.cmd_rollout_gate(SimpleNamespace(profile="wave1"))
                self.assertEqual(rc_rollout, 0)
                rollout_payload = json.loads(out_rollout.getvalue())
                self.assertEqual(rollout_payload["gate"], "pass")

    def test_incident_report_includes_reflection_and_stop_gaps(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            repo = Path(td)
            trace = repo / "logs/agent_traces.jsonl"
            rows = [
                {"ts": "2026-03-11T00:01:00+00:00", "run_id": "run-a", "event_type": "stop_signal_received", "level": "warn", "component": "policy", "status": "warn", "data": {}},
                {"ts": "2026-03-11T00:01:01+00:00", "run_id": "run-b", "event_type": "stop_signal_received", "level": "warn", "component": "policy", "status": "warn", "data": {}},
                {"ts": "2026-03-11T00:01:02+00:00", "run_id": "run-a", "event_type": "stop_signal_honored", "level": "info", "component": "policy", "status": "completed", "data": {}},
                {
                    "ts": "2026-03-11T00:01:03+00:00",
                    "run_id": "run-c",
                    "event_type": "policy_violation_detected",
                    "level": "error",
                    "component": "eval",
                    "status": "error",
                    "data": {"reflection_validation": {"valid": False, "errors": ["missing required field: proposed_change"]}},
                },
            ]
            self._write_trace(trace, rows)

            with patch.object(swarmctl, "_repo_root", return_value=repo), patch.dict(
                os.environ, {"AGENT_OS_TRACE_FILE": str(trace)}, clear=False
            ):
                out = io.StringIO()
                with redirect_stdout(out):
                    rc = swarmctl.cmd_incident_report(SimpleNamespace())
                self.assertEqual(rc, 0)
                payload = json.loads(out.getvalue())
                self.assertEqual(payload["self_reflection_rejections"], 1)
                self.assertEqual(payload["stop_not_honored_count"], 1)
                self.assertIn("run-b", payload["stop_not_honored_run_ids"])


if __name__ == "__main__":
    unittest.main()
