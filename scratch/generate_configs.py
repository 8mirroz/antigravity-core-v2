import os
import yaml
from pathlib import Path

base_dir = Path("/Users/user/antigravity-core")

def write_yaml(path, data):
    path.parent.mkdir(parents=True, exist_ok=True)
    with open(path, 'w') as f:
        yaml.dump(data, f, sort_keys=False)

# system.yaml
write_yaml(base_dir / "configs/system.yaml", {
    "os_name": "AetherForge OS",
    "version": "1.1.0",
    "environment": "sandbox",
    "debug": True
})

# projects.yaml (no specific schema yet but let's make it an object)
write_yaml(base_dir / "configs/projects.yaml", {
    "active_project": "game-dev"
})

# router
for router_name in ["complexity", "domain", "risk", "model", "tool", "execution"]:
    write_yaml(base_dir / f"configs/router/{router_name}_router.yaml", {
        "router_id": f"{router_name}_router",
        "type": router_name,
        "default_route": "fallback",
        "rules": [
            {"condition": "default", "route": "default_route"}
        ]
    })

# agents/roles
roles = ["orchestrator", "architect", "engineer", "reviewer", "researcher", "qa", "security", "memory_librarian", "game_designer", "gameplay_engineer", "ui_designer", "vfx_designer"]
for role in roles:
    write_yaml(base_dir / f"configs/agents/roles/{role}.yaml", {
        "role_id": role,
        "description": f"Role: {role}",
        "capabilities": [role],
        "allowed_tools": [],
        "execution_mode": "CONTROLLED_AUTONOMY"
    })

# agents/councils
write_yaml(base_dir / "configs/agents/councils/c4_c5_council.yaml", {
    "role_id": "c4_c5_council",
    "description": "Council for complex tasks",
    "capabilities": ["architecture_review"],
    "allowed_tools": [],
    "execution_mode": "PLANNED_EXECUTION"
})

# workflows
workflows = ["discovery_to_delivery", "code_patch", "research_report", "doc_generation", "game_concept_to_gdd", "game_asset_pipeline", "godot_implementation", "playtest_loop"]
for wf in workflows:
    write_yaml(base_dir / f"configs/workflows/{wf}.yaml", {
        "workflow_id": wf,
        "description": f"Workflow {wf}",
        "phases": [
            {"phase_id": "init", "agents": ["orchestrator"], "outputs": ["plan"]}
        ]
    })

# memory
write_yaml(base_dir / "configs/memory/memory_policy.yaml", {
    "policy_id": "global",
    "write_rules": ["no secrets"],
    "promotion_rules": ["needs 2 reuses"],
    "retention_rules": ["keep forever"]
})
write_yaml(base_dir / "configs/memory/promotion_rules.yaml", {"rules": []})
write_yaml(base_dir / "configs/memory/retention_policy.yaml", {"rules": []})
write_yaml(base_dir / "configs/memory/retrieval_profiles.yaml", {"profiles": []})

# evals
evals = ["quality_gates", "benchmark_matrix", "redteam_policy", "game_dev_eval"]
for e in evals:
    write_yaml(base_dir / f"configs/evals/{e}.yaml", {
        "gate_id": e,
        "type": "universal",
        "description": "Gate desc",
        "block_on_fail": True,
        "rules": ["check1"]
    })

# mcp
write_yaml(base_dir / "configs/mcp/servers.yaml", {"servers": []})
write_yaml(base_dir / "configs/mcp/permissions.yaml", {"deny_by_default": True})
write_yaml(base_dir / "configs/mcp/tool_registry.yaml", {"tools": []})

# adapters
adapters = ["agent_runtimes", "model_gateways", "memory_backends", "eval_backends", "workflow_runtimes"]
for a in adapters:
    write_yaml(base_dir / f"configs/adapters/{a}.yaml", {"adapters": []})

# governance
govs = ["autonomy_policy", "filesystem_policy", "secrets_policy", "rollback_policy", "self_evolution_policy"]
for g in govs:
    write_yaml(base_dir / f"configs/governance/{g}.yaml", {
        "policy_id": g,
        "rules": []
    })

print("Generated all configs.")
