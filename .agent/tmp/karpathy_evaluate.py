#!/usr/bin/env python3
"""Karpathy Loop — Iteration 221: Re-evaluate with fixed test corpus matching."""
import json, yaml, hashlib, datetime, pathlib, copy

ROOT = pathlib.Path("/Users/user/antigravity-core")
ROUTER_PATH = ROOT / "configs/orchestrator/router.yaml"
CORPUS_PATH = ROOT / "vault/loops/karpathy/test_corpus_v2.yaml"
CANDIDATES_DIR = ROOT / "vault/loops/karpathy/candidates"
RESULTS_PATH = ROOT / "vault/loops/karpathy/results.jsonl"
HISTORY_PATH = ROOT / "vault/loops/karpathy/results/history.jsonl"
STATE_PATH = ROOT / "vault/loops/.evolve-state.json"
STATE_TXT = ROOT / "vault/loops/.evolve-state"

with open(ROUTER_PATH) as f: router = yaml.safe_load(f)
with open(CORPUS_PATH) as f: corpus = yaml.safe_load(f)
tests = corpus["tests"]
total = len(tests)

def check_cmp(actual, expected):
    """Returns (ok, msg). Supports <=, >=, > operators and | for alternatives."""
    e = str(expected).strip()
    a = str(actual).strip()
    if e.startswith("<="):
        v = float(e[2:].strip())
        return float(a) <= v, None
    if e.startswith(">="):
        v = float(e[2:].strip())
        return float(a) >= v, None
    if e.startswith(">"):
        v = float(e[1:].strip())
        return float(a) > v, None
    if "|" in e:
        parts = [p.strip() for p in e.split("|") if p.strip()]
        if any(p.lower() in a.lower() for p in parts):
            return True, None
        return False, f"expected [{','.join(parts)}] in '{a[:80]}'"
    if e.lower() in a.lower() or a == e:
        return True, None
    return False, f"expected '{e}' vs '{a[:80]}'"

def evaluate(rc, tests):
    tiers = rc.get("routing",{}).get("tiers",{})
    routing = rc.get("routing",{})
    memory = rc.get("memory",{})
    adapt = rc.get("adaptation",{})
    passed, results = 0, []

    for test in tests:
        name = test["name"]; inp = test["input"]; exp = test["expected"]
        c = inp.get("complexity","C1"); tier = tiers.get(c,{})
        fails = []

        if "tier" in exp and exp["tier"] != c:
            fails.append(f"tier: {exp['tier']} vs {c}")

        for k, src, default in [
            ("workflow", tier.get("workflow",""), ""),
            ("max_tools", tier.get("max_tools",0), 0),
            ("routing_threshold_chars", tier.get("routing_threshold_chars",0), 0),
            ("routing_threshold", tier.get("routing_threshold",0), 0),
            ("fallback_chain_length", len(tier.get("fallback_chain",[])), 0),
            ("threshold", tier.get("routing_threshold",0), 0),
        ]:
            if k in exp:
                ok, msg = check_cmp(src, exp[k])
                if not ok: fails.append(f"{k}: {msg}")

        for k, src in [
            ("model_substring", tier.get("primary_model","")),
            ("model", tier.get("primary_model","")),
        ]:
            if k in exp:
                ok, msg = check_cmp(src, exp[k])
                if not ok: fails.append(msg)

        if "ralph_enabled" in exp:
            tr = tier.get("ralph_loop",{})
            g = tr.get("enabled", routing.get("ralph_loop",{}).get("global_enabled",False))
            if bool(g) != bool(exp["ralph_enabled"]):
                fails.append(f"ralph_enabled: {exp['ralph_enabled']} vs {g}")
        if "ralph_iters" in exp:
            tr = tier.get("ralph_loop",{})
            ok, msg = check_cmp(tr.get("iterations",0), exp["ralph_iters"])
            if not ok: fails.append(f"ralph_iters: {msg}")
        if "cross_agent" in exp:
            g = tier.get("cross_agent_enabled",False)
            if bool(g) != bool(exp["cross_agent"]):
                fails.append(f"cross_agent: {exp['cross_agent']} vs {g}")
        if "human_audit" in exp:
            g = tier.get("human_audit_required",False)
            if bool(g) != bool(exp["human_audit"]):
                fails.append(f"human_audit: {exp['human_audit']} vs {g}")
        if "council" in exp:
            g = tier.get("council_required",False)
            if bool(g) != bool(exp["council"]):
                fails.append(f"council: {exp['council']} vs {g}")
        if "forbid_cycles" in exp:
            g = routing.get("handoff_safeguards",{}).get("forbid_cycles",False)
            if bool(g) != bool(exp["forbid_cycles"]):
                fails.append(f"forbid_cycles: {exp['forbid_cycles']} vs {g}")
        for k in ["max_chain_depth","chain_depth"]:
            if k in exp:
                g = routing.get("handoff_safeguards",{}).get("max_chain_depth",99)
                ok, msg = check_cmp(g, exp[k])
                if not ok: fails.append(f"{k}: {msg}")
        if "smart_routing_used" in exp:
            g = tier.get("smart_model_routing", routing.get("smart_model_routing",{}).get("enabled",False))
            if bool(g) != bool(exp["smart_routing_used"]):
                fails.append(f"smart_routing: {exp['smart_routing_used']} vs {g}")
        if "working_memory_ttl_hours" in exp:
            g = memory.get("working_memory",{}).get("ttl_hours",0) or 0
            ok, msg = check_cmp(g, exp["working_memory_ttl_hours"])
            if not ok: fails.append(f"memory_ttl: {msg}")
        if "min_confidence" in exp:
            g = float(memory.get("retrieval",{}).get("min_confidence",0) or 0)
            ok, msg = check_cmp(g, exp["min_confidence"])
            if not ok: fails.append(f"min_confidence: {msg}")
        if "retro_capture" in exp:
            if bool(adapt.get("retro_capture",False)) != bool(exp["retro_capture"]):
                fails.append(f"retro_capture: {exp['retro_capture']} vs {adapt.get('retro_capture',False)}")
        if "self_learning_enabled" in exp:
            g = adapt.get("self_learning_loop",{}).get("enabled",False)
            if bool(g) != bool(exp["self_learning_enabled"]):
                fails.append(f"self_learning: {exp['self_learning_enabled']} vs {g}")
        if "semantic_backend" in exp:
            g = memory.get("retrieval",{}).get("semantic_backend","")
            if g != exp["semantic_backend"]: fails.append(f"semantic_backend: {exp['semantic_backend']} vs {g}")
        if "engine" in exp:
            g = memory.get("retrieval",{}).get("engine","")
            if g != exp["engine"]: fails.append(f"engine: {exp['engine']} vs {g}")

        if not fails:
            passed += 1
        results.append({"name": name, "passed": len(fails)==0, "failures": fails[:3]})
    return passed/len(tests), results

current_hash = hashlib.sha256(json.dumps(router, sort_keys=True).encode()).hexdigest()[:12]
print(f"Current hash: {current_hash}")

score, results = evaluate(router, tests)
passed = sum(1 for r in results if r["passed"])
print(f"Router score on v2 corpus: {score:.4f} ({passed}/{total})")
for r in results:
    if not r["passed"]:
        print(f"  FAIL: {r['name']} — {'; '.join(r['failures'])}")
print()
print(json.dumps({"hash": current_hash, "score": round(score,4), "passed": passed, "total": total}))