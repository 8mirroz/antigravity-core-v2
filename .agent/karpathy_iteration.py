#!/usr/bin/env python3
"""Karpathy Loop — Novel Mutation Batch"""
import subprocess
import yaml
import json
import shutil
from datetime import datetime


def parse_eval_result(stdout):
    """Parse JSON from stdout (skip the 'Evaluating:' status line)."""
    lines = stdout.strip().split('\n')
    for i, line in enumerate(lines):
        if line.strip().startswith('{'):
            return json.loads('\n'.join(lines[i:]))
    raise ValueError(f"No JSON found in stdout: {stdout[:200]}")

ROUTER = "/Users/user/antigravity-core/configs/orchestrator/router.yaml"
EVAL_SCRIPT = "/Users/user/antigravity-core/.agent/test_corpus/run_router_eval.py"
BACKUP_DIR = "/Users/user/antigravity-core/artifacts/router-backups/"
HISTORY = "/Users/user/antigravity-vault/loops/karpathy/results/history.jsonl"
CANDIDATE = "/tmp/router_candidate.yaml"
TS = datetime.now().strftime("%Y%m%d-%H%M%S")

with open(ROUTER) as f:
    router = yaml.safe_load(f)

result = subprocess.run(
    ["python3", EVAL_SCRIPT, ROUTER],
    capture_output=True, text=True, cwd="/Users/user/antigravity-core"
)
try:
    baseline = parse_eval_result(result.stdout)
    baseline_score = baseline["score"]
    print(f"Baseline: {baseline_score} ({baseline['passed']}/{baseline['total']})")
except Exception as e:
    baseline_score = 0.0
    print(f"BASELINE EVAL ERROR: {e}, stdout={repr(result.stdout[:200])}")

mutations = [
    ("C3 routing_threshold_chars: 280->260",          {"routing.tiers.C3.routing_threshold_chars": 260}),
    ("C3 routing_threshold: 280->260",                {"routing.tiers.C3.routing_threshold": 260}),
    ("C2 routing_threshold_chars: 160->145",         {"routing.tiers.C2.routing_threshold_chars": 145}),
    ("C2 routing_threshold: 160->145",               {"routing.tiers.C2.routing_threshold": 145}),
    ("C1 routing_threshold: 80->75",                  {"routing.tiers.C1.routing_threshold": 75}),
    ("C4 routing_threshold: 450->430",                {"routing.tiers.C4.routing_threshold": 430}),
    ("C4 routing_threshold_chars: 450->430",          {"routing.tiers.C4.routing_threshold_chars": 430}),
    ("C5 routing_threshold: 999->900",                {"routing.tiers.C5.routing_threshold": 900}),
    ("C5 routing_threshold_chars: 999->900",           {"routing.tiers.C5.routing_threshold_chars": 900}),
    ("working_memory ttl: 48->36h",                   {"memory.working_memory.ttl_hours": 36}),
    ("working_memory entries: 75->50",                {"memory.working_memory.max_entries": 50}),
    ("C2 add ralph_loop (new)",                       {"routing.tiers.C2.ralph_loop": {"enabled": True, "iterations": 2, "scoring_threshold": 0.85}}),
    ("C1 primary_model: gemini-2.0-flash-lite",       {"routing.tiers.C1.primary_model": "google/gemini-2.0-flash-lite"}),
    ("C2 primary_model: deepseek-v3:free",             {"routing.tiers.C2.primary_model": "deepseek/deepseek-v3:free"}),
    ("C3 primary_model: deepseek-r1:free",             {"routing.tiers.C3.primary_model": "deepseek/deepseek-r1:free"}),
    ("C3 max_tools: 30->28",                          {"routing.tiers.C3.max_tools": 28}),
    ("C4 max_tools: 50->45",                          {"routing.tiers.C4.max_tools": 45}),
    ("C2 max_tools: 12->10",                          {"routing.tiers.C2.max_tools": 10}),
    ("C1 max_tools: 3->2",                            {"routing.tiers.C1.max_tools": 2}),
    ("C3 routing_threshold: 280->270",               {"routing.tiers.C3.routing_threshold": 270}),
]

results = []
best_score = baseline_score
best_name = "BASELINE"
best_mutation = None

for i, (name, changes) in enumerate(mutations):
    router_mut = yaml.safe_load(open(ROUTER))
    for path, value in changes.items():
        keys = path.split(".")
        d = router_mut
        for k in keys[:-1]:
            d = d.setdefault(k, {})
        d[keys[-1]] = value
    
    with open(CANDIDATE, "w") as f:
        yaml.dump(router_mut, f, default_flow_style=False, sort_keys=False)
    
    result = subprocess.run(
        ["python3", EVAL_SCRIPT, CANDIDATE],
        capture_output=True, text=True, cwd="/Users/user/antigravity-core"
    )
    try:
        eval_result = parse_eval_result(result.stdout)
        score = eval_result["score"]
        passed = eval_result["passed"]
    except Exception as e:
        score = 0.0
        passed = 0
        print(f"  EVAL ERROR: {e}")
    
    improved = score > best_score
    if improved:
        best_score = score
        best_name = name
        best_mutation = yaml.safe_load(open(CANDIDATE))
    
    results.append({
        "iter": 95 + i,
        "mutation": name,
        "score": score,
        "passed": passed,
        "improved": improved,
        "best_score": max(best_score, baseline_score)
    })
    
    status = "NEW BEST" if score > baseline_score else ("PEAK" if score == 1.0 else "   ")
    print(f"  [{status}] {name}: score={score:.4f} ({passed}/20)")

print(f"\n{'='*60}")
print(f"Baseline:   {baseline_score}")
print(f"Best found: {best_name} → score={best_score}")
print(f"{'='*60}")

# Apply best if improved
if best_score > baseline_score:
    new_backup = f"{BACKUP_DIR}karpathy-iter95plus-{TS}.yaml"
    shutil.copy(ROUTER, new_backup)
    with open(CANDIDATE, "w") as f:
        yaml.dump(best_mutation, f, default_flow_style=False, sort_keys=False)
    shutil.copy(CANDIDATE, ROUTER)
    print(f"\nAPPLIED: {best_name} as new best")
    print(f"Backup: {new_backup}")
else:
    print("\nNo improvement found. Router unchanged.")

# Append to history
with open(HISTORY, "a") as f:
    for r in results:
        f.write(json.dumps(r, ensure_ascii=False) + "\n")
print(f"Logged {len(results)} results to history.jsonl")
