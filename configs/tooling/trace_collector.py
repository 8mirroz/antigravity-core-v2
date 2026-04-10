import json
import os
from datetime import datetime, timezone
from pathlib import Path
import uuid

DEFAULT_TRACE_FILE = str(Path(__file__).resolve().parents[2] / "logs" / "agent_traces.jsonl")
TRACE_FILE = os.environ.get('AGENT_OS_TRACE_FILE', DEFAULT_TRACE_FILE)
SCHEMA_VERSION = "2.0"


def _utc_now_iso():
    return datetime.now(tz=timezone.utc).isoformat()


def _write_event(row):
    os.makedirs(os.path.dirname(TRACE_FILE), exist_ok=True)
    with open(TRACE_FILE, 'a', encoding='utf-8') as f:
        f.write(json.dumps(row, ensure_ascii=False) + '\n')


def _base_event(event_type, run_id, component, *, level="info", task_type=None, complexity=None):
    row = {
        "ts": _utc_now_iso(),
        "run_id": run_id,
        "event_type": event_type,
        "level": level,
        "component": component,
        "data": {},
    }
    if task_type:
        row["task_type"] = task_type
    if complexity:
        row["complexity"] = complexity
    return row

def log_trace(task_type, complexity, path, ralph_loop_data, tools_used, tool_stats, token_stats, duration, outcome, ki_gen, pattern_ext, escalation_reason=None):
    run_id = str(uuid.uuid4())

    summary = _base_event("task_run_summary", run_id, "agent", task_type=task_type, complexity=complexity)
    summary.update(
        {
            "status": outcome,
            "message": f"Task run summary captured via trace_collector.py ({path} path)",
            "data": {
                "path": path,
                "tools_used": tools_used,
                "tool_calls_total": tool_stats.get('total', 0),
                "tool_calls_success": tool_stats.get('success', 0),
                "tokens_input": token_stats.get('input', 0),
                "tokens_output": token_stats.get('output', 0),
                "duration_seconds": duration,
                "ki_generated": ki_gen,
                "pattern_extracted": pattern_ext,
                "escalation_reason": escalation_reason,
            },
        }
    )
    _write_event(summary)

    if isinstance(ralph_loop_data, dict) and ralph_loop_data:
        ralph_event = _base_event("ralph_iteration_scored", run_id, "ralph", task_type=task_type, complexity=complexity)
        ralph_event.update(
            {
                "status": "ok" if ralph_loop_data.get("enabled") else "completed",
                "model": ralph_loop_data.get("model_used"),
                "message": "Ralph loop score snapshot",
                "data": {
                    "ralph_loop": ralph_loop_data,
                    "weighted_total": (ralph_loop_data.get("score") or {}).get("weighted_total"),
                },
            }
        )
        _write_event(ralph_event)

    if ki_gen or pattern_ext:
        retro = _base_event("retro_written", run_id, "retro", task_type=task_type, complexity=complexity)
        retro.update(
            {
                "status": "ok",
                "message": "Retro/pattern capture flags recorded",
                "data": {
                    "ki_generated": bool(ki_gen),
                    "pattern_extracted": bool(pattern_ext),
                },
            }
        )
        _write_event(retro)

def log_ab_test(run_id, model, status="ok", message=None, data=None):
    event = _base_event("model_ab_test_decision", run_id, "router", level="info")
    event.update({"status": status, "model": model})
    if message: event["message"] = message
    if data: event["data"] = data
    _write_event(event)

def log_handoff(run_id, status="ok", model=None, message=None, data=None):
    event = _base_event("handoff_executed", run_id, "agent", level="info")
    event.update({"status": status})
    if model: event["model"] = model
    if message: event["message"] = message
    if data: event["data"] = data
    _write_event(event)

def log_sandbox(run_id, status="ok", duration_ms=None, message=None, data=None):
    event = _base_event("sandbox_execution_result", run_id, "ralph", level="info")
    event.update({"status": status})
    if duration_ms: event["duration_ms"] = duration_ms
    if message: event["message"] = message
    if data: event["data"] = data
    _write_event(event)

def log_auto_evo(run_id, status="ok", message=None, data=None):
    event = _base_event("auto_evo_promotion", run_id, "retro", level="info")
    event.update({"status": status})
    if message: event["message"] = message
    if data: event["data"] = data
    _write_event(event)

def log_revenue_gate(run_id, status="ok", message=None, data=None):
    event = _base_event("revenue_gate_check", run_id, "triage", level="info")
    event.update({"status": status})
    if message: event["message"] = message
    if data: event["data"] = data
    _write_event(event)

def log_benchmark(run_id, model, status="ok", message=None, data=None):
    event = _base_event("benchmark_run_completed", run_id, "eval", level="info")
    event.update({"status": status, "model": model})
    if message: event["message"] = message
    if data: event["data"] = data
    _write_event(event)

if __name__ == "__main__":
    # Example usage
    log_trace(
        task_type="T3", complexity="C3", path="quality",
        ralph_loop_data={"enabled": True, "iteration": 1, "total_iterations": 3, "model_used": "deepseek-v3-free", "score": {"correctness": 0.9, "speed": 0.8, "code_quality": 0.85, "token_efficiency": 0.9, "tool_success_rate": 1.0, "weighted_total": 0.88}, "selected_as_best": True},
        tools_used=["filesystem", "github"], tool_stats={"total": 5, "success": 5},
        token_stats={"input": 4500, "output": 800}, duration=45.5, outcome="success",
        ki_gen=True, pattern_ext=False
    )
    print(f"Test trace logged to {TRACE_FILE}")
