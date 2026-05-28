import os
import yaml
from pathlib import Path

base_dir = Path("/Users/user/antigravity-core/project-packs/game-dev")

def write_yaml(path, data):
    path.parent.mkdir(parents=True, exist_ok=True)
    with open(path, 'w') as f:
        yaml.dump(data, f, sort_keys=False)

def write_md(path, content):
    path.parent.mkdir(parents=True, exist_ok=True)
    with open(path, 'w') as f:
        f.write(content)

write_yaml(base_dir / "pack.yaml", {
    "pack_id": "game-dev",
    "version": "1.1.0",
    "default_build_profile": "local",
    "required_adapters": [],
    "project_type": "game_dev",
    "supported_engines": ["Godot", "Unity optional", "Unreal optional"],
    "primary_engine": "Godot",
    "subdomains": ["match3", "idle", "casual_mobile", "puzzle", "simulation", "planet_builder", "ui_vfx_heavy"],
    "agents": ["game_designer", "gameplay_engineer", "economy_designer", "level_designer", "ui_designer", "vfx_designer", "audio_designer", "qa", "monetization_reviewer", "performance_engineer"],
    "workflows": ["game_concept_to_gdd", "mechanic_design", "level_design", "asset_pipeline", "godot_implementation", "vfx_animation_pipeline", "playtest_loop", "balancing_loop", "release_checklist"],
    "quality_gates": ["core_loop_clarity", "mechanic_fun_score", "performance_budget", "mobile_readiness", "asset_import_ready", "godot_scene_integrity", "input_latency_budget", "monetization_ethics", "playtest_feedback_required"]
})

write_yaml(base_dir / "agents.yaml", {"agents": []})
write_yaml(base_dir / "workflows.yaml", {"workflows": []})
write_yaml(base_dir / "memory_policy.yaml", {"policy": []})
write_yaml(base_dir / "quality_gates.yaml", {"gates": []})

templates = ["GDD.md", "MECHANICS_SPEC.md", "GODOT_IMPLEMENTATION_PLAN.md", "ASSET_PIPELINE.md", "PLAYTEST_REPORT.md", "RELEASE_CHECKLIST.md"]
for tmpl in templates:
    write_md(base_dir / f"output_templates/{tmpl}", f"# {tmpl}\n\nTemplate for {tmpl}")

write_yaml(base_dir / "examples/match3_project.yaml", {
    "project_name": "Match 3 Game",
    "engine": "Godot",
    "mechanics": ["procedural gems", "controlled cascade", "combo fever", "special spheres", "VFX scaling", "move gems during combo", "quick reaction timer"],
    "ui": "HUD",
    "constraints": ["mobile-first", "performance limits"]
})

print("Generated game-dev project pack.")
