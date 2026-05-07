#!/usr/bin/env python3
"""
Router Evaluation Runner for Karpathy Loop
============================================
Validates router.yaml decisions against golden-path test corpus.
Simulates routing logic by applying tier classification rules from config.
"""
import sys
import os
import yaml
import json
import random
from pathlib import Path

# ── Paths ──────────────────────────────────────────────────────────────────────
CORPUS_DIR = Path("/Users/user/antigravity-core/.agent/test_corpus")
ROUTER_PATH = Path("/Users/user/antigravity-core/configs/orchestrator/router.yaml")
CANDIDATE_PATH = Path("/tmp/router_candidate.yaml")

# ── Routing Simulator ──────────────────────────────────────────────────────────
def load_router(path):
    with open(path) as f:
        return yaml.safe_load(f)

def classify_tier(task_yaml, router):
    """Simulate the router's tier classification logic."""
    tiers = router["routing"]["tiers"]
    
    # C5: Critical — security, payments, infrastructure, uncertainty
    if task_yaml.get("security_critical") or task_yaml.get("payment_related"):
        return "C5"
    
    # C5: Council required
    if task_yaml.get("complexity_signal") == "critical":
        return "C5"
    
    # C4: Cross-domain, architecture, complex
    if task_yaml.get("cross_domain"):
        return "C4"
    
    files = task_yaml.get("files_affected", 1)
    lines = task_yaml.get("lines_changed", 1)
    contracts = task_yaml.get("has_contracts", False)
    deps = task_yaml.get("has_deps", False)
    
    # C4: Large-scale changes
    if files >= 12 or lines >= 300:
        return "C4"
    
    # C3: 3+ files or contracts or integration
    if files >= 3 or contracts or task_yaml.get("complexity_signal") == "medium":
        return "C3"
    
    # C2: Simple logic, tests
    if task_yaml.get("has_tests") or task_yaml.get("complexity_signal") == "simple":
        return "C2"
    
    # C1: Trivial
    return "C1"

def get_tier_config(tier, router):
    return router["routing"]["tiers"].get(tier, {})

def normalize_workflow(path):
    """Normalize workflow path to short form: configs/registry/workflows/path-X.yaml → path-X.yaml"""
    if not path:
        return path
    return Path(path).name

def evaluate_task(task_yaml, router):
    """Run all validation checks for a single task."""
    expected_tier = task_yaml["expected_tier"]
    classified_tier = classify_tier(task_yaml, router)
    tier_config = get_tier_config(classified_tier, router)
    
    checks = task_yaml.get("validation", {})
    results = {
        "task_id": task_yaml["id"],
        "expected_tier": expected_tier,
        "classified_tier": classified_tier,
        "passed": True,
        "checks": []
    }
    
    # 1. Tier matched
    tier_ok = classified_tier == expected_tier
    results["checks"].append({
        "name": "tier_matched",
        "value": tier_ok,
        "expected": expected_tier,
        "got": classified_tier
    })
    if not tier_ok:
        results["passed"] = False
    
    # 2. Workflow matched (if specified)
    if "expected_workflow" in task_yaml:
        actual_wf = normalize_workflow(tier_config.get("workflow"))
        expected_wf = task_yaml["expected_workflow"]
        wf_ok = actual_wf == expected_wf
        results["checks"].append({
            "name": "workflow_matched",
            "value": wf_ok,
            "expected": expected_wf,
            "got": actual_wf
        })
        if not wf_ok:
            results["passed"] = False
    
    # 3. Tool count within limits
    if "pass_criteria" in checks:
        for criterion in checks["pass_criteria"]:
            if isinstance(criterion, str) and criterion.startswith("no_overkill"):
                max_tools = tier_config.get("max_tools", 999)
                expected_tools = task_yaml.get("expected_tools", 1)
                tool_ok = expected_tools <= max_tools
                results["checks"].append({
                    "name": "no_overkill",
                    "value": tool_ok,
                    "max_allowed": max_tools,
                    "expected_needed": expected_tools
                })
    
    # 4. Ralph loop enabled for C3+
    if "ralph_enabled" in str(checks):
        ralph_ok = bool(tier_config.get("ralph_loop", {}).get("enabled"))
        results["checks"].append({
            "name": "ralph_enabled",
            "value": ralph_ok,
            "tier": classified_tier
        })
        if not ralph_ok:
            results["passed"] = False
    
    # 5. Human audit for C4+
    if "human_audit" in str(checks):
        audit_ok = tier_config.get("human_audit_required", False)
        results["checks"].append({
            "name": "human_audit",
            "value": audit_ok,
            "tier": classified_tier
        })
        if not audit_ok:
            results["passed"] = False
    
    # 6. Council required for C5
    if "council_required" in str(checks):
        council_ok = tier_config.get("council_required", False)
        results["checks"].append({
            "name": "council_required",
            "value": council_ok,
            "tier": classified_tier
        })
        if not council_ok:
            results["passed"] = False
    
    return results

def run_evaluation(router_path):
    """Run full evaluation against test corpus."""
    router = load_router(router_path)
    
    tasks = sorted(CORPUS_DIR.glob("task-*.yaml"))
    if not tasks:
        return {"error": "No test tasks found", "score": 0.0, "total": 0, "passed": 0}
    
    results = []
    passed = 0
    
    for task_file in tasks:
        with open(task_file) as f:
            task_yaml = yaml.safe_load(f)
        
        result = evaluate_task(task_yaml, router)
        results.append(result)
        if result["passed"]:
            passed += 1
    
    score = passed / len(tasks)
    
    return {
        "score": round(score, 4),
        "total": len(tasks),
        "passed": passed,
        "failed": len(tasks) - passed,
        "details": results
    }

# ── CLI ────────────────────────────────────────────────────────────────────────
if __name__ == "__main__":
    router_to_test = sys.argv[1] if len(sys.argv) > 1 else str(ROUTER_PATH)
    
    print(f"Evaluating: {router_to_test}")
    result = run_evaluation(router_to_test)
    
    print(json.dumps(result, indent=2))
    
    # Exit code = 0 if score >= 0.75, else 1
    sys.exit(0 if result["score"] >= 0.75 else 1)
