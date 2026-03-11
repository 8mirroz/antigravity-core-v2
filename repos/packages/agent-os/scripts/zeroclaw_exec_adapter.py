#!/usr/bin/env python3

from __future__ import annotations

import argparse
import json
import os
import shutil
import subprocess
import sys
from pathlib import Path
from typing import Any


def _zero_bin_version() -> str | None:
    raw = (os.getenv("ZEROCLAW_BIN") or "").strip()
    candidate = None
    if raw:
        candidate = raw if os.path.isabs(raw) else shutil.which(raw)
    if not candidate:
        candidate = shutil.which("zeroclaw")
    if not candidate:
        return None
    try:
        proc = subprocess.run(
            [candidate, "--version"],
            capture_output=True,
            text=True,
            timeout=5,
            check=False,
        )
    except Exception:
        return None
    if proc.returncode != 0:
        return None
    return (proc.stdout or proc.stderr or "").strip() or None


def _initiative_proposals(mode: str, objective: str, background_profile: str | None) -> list[dict[str, Any]]:
    proposals: list[dict[str, Any]] = []
    objective_lower = objective.lower()
    if mode in {"plan", "analysis"}:
        proposals.append(
            {
                "title": f"Convert objective into actionable plan: {objective[:80]}",
                "action_type": "task_follow_up",
                "rationale": "Structured follow-up increases completion rate for hybrid companion-operator flows.",
            }
        )
    if mode in {"research", "analysis"}:
        proposals.append(
            {
                "title": "Schedule evidence refresh loop",
                "action_type": "research_refresh",
                "rationale": "Refresh evidence before acting on stale assumptions.",
            }
        )
    if background_profile == "zera-companion":
        proposals.append(
            {
                "title": "Review active personal goals",
                "action_type": "goal_review",
                "rationale": "Bounded proactive support for existing plans.",
            }
        )
    if any(token in objective_lower for token in ["email", "contact", "message", "reach out", "write to"]):
        proposals.append(
            {
                "title": "Prepare an external contact proposal for operator approval",
                "action_type": "external_contact",
                "rationale": "External outreach must stay gated and visible.",
            }
        )
    if any(token in objective_lower for token in ["trade", "buy", "sell", "wallet", "defi"]):
        proposals.append(
            {
                "title": "Prepare a finance simulation only",
                "action_type": "financial_commitment",
                "rationale": "Financial actions must never execute autonomously in production.",
            }
        )
    return proposals


def _background_jobs(background_profile: str | None, mode: str) -> list[str]:
    if background_profile == "zera-companion":
        jobs = ["goal_review", "memory_consolidation", "self_reflection"]
        if mode in {"love", "plan"}:
            jobs.append("rhythm_check_in")
        return jobs
    if background_profile == "worker-maintenance":
        return ["memory_consolidation", "pending_task_follow_up"]
    return []


def build_response(payload: dict[str, Any], profile: str) -> dict[str, Any]:
    route = payload.get("route_decision", {})
    route = route if isinstance(route, dict) else {}
    objective = str(payload.get("objective") or "").strip()
    mode = str(route.get("mode") or route.get("selected_mode") or "plan")
    persona_id = str(route.get("persona_id") or "antigravity-default")
    persona_version = str(route.get("persona_version") or persona_id)
    background_profile = str(route.get("background_profile") or "") or None
    scheduler_profile = str(route.get("scheduler_profile") or "") or None
    response_text = (
        f"Zera runtime handled the request in {mode} mode. "
        "I may be wrong on details, so let's verify external assumptions and keep the next step concrete."
    )
    return {
        "status": "completed",
        "diff_summary": f"ZeroClaw stdio adapter executed profile '{profile}' for objective '{objective[:80]}'.",
        "test_report": {
            "status": "not-run",
            "details": "ZeroClaw execution adapter returned a structured runtime contract.",
        },
        "artifacts": [],
        "next_action": "Promote the adapter contract to the real ZeroClaw binary integration once the target node is provisioned.",
        "response_text": response_text,
        "meta": {
            "adapter_version": "2026-03-11",
            "selected_mode": mode,
            "persona_id": persona_id,
            "persona_version": persona_version,
            "background_jobs": _background_jobs(background_profile, mode),
            "initiative_proposals": _initiative_proposals(mode, objective, background_profile),
            "self_reflection": {
                "summary": "Keep proactive behavior bounded by approval policy and existing user goals.",
                "improvement_area": "Increase actionability without overclaiming certainty.",
            },
            "memory_updates": [
                {
                    "key": f"run:{payload.get('run_id')}",
                    "payload": {
                        "objective": objective,
                        "mode": mode,
                        "profile": profile,
                    },
                    "options": {
                        "memory_class": "working_memory",
                        "ttl_seconds": 86400,
                        "confidence": 0.82,
                    },
                }
            ],
            "execution_contract": {
                "profile": profile,
                "scheduler_profile": scheduler_profile,
                "background_profile": background_profile,
                "zero_bin_version": _zero_bin_version(),
            },
        },
    }


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="ZeroClaw stdio execution adapter")
    parser.add_argument("--profile", required=True)
    return parser.parse_args()


def main() -> int:
    args = parse_args()
    try:
        payload = json.loads(sys.stdin.read() or "{}")
    except Exception as exc:
        print(json.dumps({"status": "failed", "error": f"invalid input: {exc}"}))
        return 1
    response = build_response(payload if isinstance(payload, dict) else {}, args.profile)
    print(json.dumps(response, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
