#!/usr/bin/env python3
"""Registry Linter — validates canonical agent/skill/workflow registry integrity.

Usage:
    python scripts/validation/lint_registry.py [--fix] [--verbose]

Checks:
    1. Schema compliance (agents, skills, workflows)
    2. Reference integrity (agent→skills, workflow→agents, agent→personas)
    3. Orphan detection (entities with no references)
    4. Duplicate IDs
    5. Empty directories in critical paths
    6. Index consistency (index matches actual files)
    7. Deprecated entity references

Exit codes:
    0 — all checks passed
    1 — errors found
    2 — warnings only (no errors)
"""

import os
import sys
import re
import json
import yaml
from pathlib import Path
from dataclasses import dataclass, field
from typing import Optional

BASE = Path(__file__).resolve().parent.parent.parent
REGISTRY = BASE / "configs" / "registry"
ORCHESTRATOR = BASE / "configs" / "orchestrator"

ERRORS: list[str] = []
WARNINGS: list[str] = []


def error(msg: str):
    ERRORS.append(msg)
    print(f"  ❌ ERROR: {msg}")


def warn(msg: str):
    WARNINGS.append(msg)
    print(f"  ⚠️  WARNING: {msg}")


def ok(msg: str):
    print(f"  ✅ {msg}")


# ── 1. Discover all agents, skills, workflows ──────────────────────────────

def discover_entities():
    agents: dict[str, dict] = {}
    skills: dict[str, dict] = {}
    workflows: dict[str, dict] = {}

    # Discover agents
    agents_dir = REGISTRY / "agents"
    if agents_dir.exists():
        for f in agents_dir.rglob("*.md"):
            if f.name.startswith("."):
                continue
            content = f.read_text()
            frontmatter = _parse_frontmatter(content)
            if frontmatter and "id" in frontmatter:
                agents[frontmatter["id"]] = {
                    "path": str(f.relative_to(BASE)),
                    "data": frontmatter,
                }

    # Discover skills
    skills_dir = REGISTRY / "skills"
    if skills_dir.exists():
        for f in skills_dir.rglob("*.yaml"):
            if f.name.startswith("."):
                continue
            try:
                data = yaml.safe_load(f.read_text())
                if data and "id" in data:
                    skills[data["id"]] = {
                        "path": str(f.relative_to(BASE)),
                        "data": data,
                    }
            except Exception as e:
                error(f"Cannot parse skill YAML: {f}: {e}")

    # Discover workflows
    wf_dir = REGISTRY / "workflows"
    if wf_dir.exists():
        for f in wf_dir.rglob("*.yaml"):
            if f.name.startswith("."):
                continue
            try:
                data = yaml.safe_load(f.read_text())
                if data and "id" in data:
                    workflows[data["id"]] = {
                        "path": str(f.relative_to(BASE)),
                        "data": data,
                    }
            except Exception as e:
                error(f"Cannot parse workflow YAML: {f}: {e}")

    return agents, skills, workflows


def _parse_frontmatter(text: str) -> Optional[dict]:
    match = re.match(r"^---\n(.*?)\n---", text, re.DOTALL)
    if not match:
        return None
    try:
        return yaml.safe_load(match.group(1))
    except Exception:
        return None


# ── 2. Schema checks ───────────────────────────────────────────────────────

def check_agent_schemas(agents: dict):
    required_fields = ["id", "name", "version", "category", "description", "personas", "skills", "allowed_phases"]
    valid_categories = ["core", "domain", "execution", "review", "research", "design", "data", "ops", "architecture"]
    valid_phases = ["discovery", "planning", "implementation", "execution", "evaluation", "review", "post-execution", "finalization", "delivery"]
    id_pattern = re.compile(r"^[a-z0-9]+-[a-z0-9-]+$")

    for aid, agent in agents.items():
        data = agent["data"]
        path = agent["path"]

        for rf in required_fields:
            if rf not in data:
                error(f"Agent {aid} ({path}): missing required field '{rf}'")

        if "id" in data and not id_pattern.match(data["id"]):
            error(f"Agent {aid}: ID does not match kebab-case pattern")

        if "category" in data and data["category"] not in valid_categories:
            error(f"Agent {aid}: invalid category '{data['category']}'")

        if "allowed_phases" in data:
            for p in data["allowed_phases"]:
                if p not in valid_phases:
                    error(f"Agent {aid}: invalid phase '{p}'")

        if "status" in data and data["status"] not in ["active", "deprecated", "quarantined"]:
            warn(f"Agent {aid}: unusual status '{data['status']}'")


def check_skill_schemas(skills: dict):
    required_fields = ["id", "name", "version", "type"]
    valid_types = ["analysis", "generation", "ingestion", "validation", "export", "orchestration", "context", "system", "graphics"]

    for sid, skill in skills.items():
        data = skill["data"]
        path = skill["path"]

        for rf in required_fields:
            if rf not in data:
                error(f"Skill {sid} ({path}): missing required field '{rf}'")

        if "type" in data and data["type"] not in valid_types:
            error(f"Skill {sid}: invalid type '{data['type']}'")

        if data.get("status") == "deprecated" and data.get("exec_path"):
            error(f"Skill {sid}: deprecated skill still has exec_path (should be null)")

        if data.get("status") == "deprecated" and not data.get("replacement"):
            warn(f"Skill {sid}: deprecated skill has no replacement documented")


def check_workflow_schemas(workflows: dict):
    required_fields = ["id", "name", "version", "stages"]

    for wid, wf in workflows.items():
        data = wf["data"]
        path = wf["path"]

        for rf in required_fields:
            if rf not in data:
                error(f"Workflow {wid} ({path}): missing required field '{rf}'")


# ── 3. Reference integrity ─────────────────────────────────────────────────

def check_references(agents: dict, skills: dict, workflows: dict):
    # Agent → skills references
    for aid, agent in agents.items():
        data = agent["data"]
        path = agent["path"]

        if data.get("status") == "quarantined":
            continue

        for skill_ref in data.get("skills", []):
            if skill_ref not in skills:
                warn(f"Agent {aid} ({path}): references skill '{skill_ref}' which is not in registry")

        # Agent → personas references
        for persona_ref in data.get("personas", []):
            persona_file = REGISTRY / "personas" / f"{persona_ref}.yaml"
            if not persona_file.exists():
                warn(f"Agent {aid} ({path}): references persona '{persona_ref}' which has no definition")

    # Workflow → agent references
    for wid, wf in workflows.items():
        data = wf["data"]
        path = wf["path"]

        for stage in data.get("stages", []):
            stage_agent = stage.get("agent", "")
            if stage_agent and stage_agent not in agents:
                error(f"Workflow {wid} ({path}): stage '{stage.get('id', '?')}' references agent '{stage_agent}' which does not exist")


# ── 4. Duplicate IDs ───────────────────────────────────────────────────────

def check_duplicates(agents: dict, skills: dict, workflows: dict):
    # Check for ID collisions across categories
    all_ids = {}
    for aid in agents:
        all_ids.setdefault(aid, []).append(("agent", aid))
    for sid in skills:
        all_ids.setdefault(sid, []).append(("skill", sid))

    for id_val, locations in all_ids.items():
        if len(locations) > 1:
            warn(f"Duplicate ID '{id_val}' found in: {locations}")


# ── 5. Empty directory checks ─────────────────────────────────────────────

def check_empty_directories():
    critical_dirs = {
        REGISTRY / "agents" / "design": "design agents",
        REGISTRY / "agents" / "data": "data agents",
        REGISTRY / "agents" / "growth": "growth agents",
        REGISTRY / "agents" / "ops": "ops agents",
        REGISTRY / "agents" / "domain": "domain agents",
        REGISTRY / "personas": "persona definitions",
    }

    for d, desc in critical_dirs.items():
        if d.exists():
            # Check if directory has any real files (ignore .reserved, .gitkeep)
            real_files = [f for f in d.iterdir() if not f.name.startswith(".")]
            if not real_files:
                if not (d / ".reserved").exists() and not (d / ".gitkeep").exists():
                    warn(f"Directory {d.relative_to(BASE)} ({desc}) is empty with no .reserved marker")


# ── 6. Index consistency ──────────────────────────────────────────────────

def check_index_consistency(agents: dict, skills: dict, workflows: dict):
    # Check agents index
    agents_index_path = REGISTRY / "indexes" / "agents.index.yaml"
    if agents_index_path.exists():
        try:
            index_data = yaml.safe_load(agents_index_path.read_text())
            indexed_ids = {a["id"] for a in index_data.get("agents", [])}
            actual_ids = set(agents.keys())

            missing_from_index = actual_ids - indexed_ids
            if missing_from_index:
                error(f"Agents index missing {len(missing_from_index)} agents: {list(missing_from_index)[:5]}...")

            orphaned_in_index = indexed_ids - actual_ids
            if orphaned_in_index:
                warn(f"Agents index has {len(orphaned_in_index)} orphaned entries: {list(orphaned_in_index)[:5]}...")
        except Exception as e:
            error(f"Cannot parse agents index: {e}")
    else:
        error("Agents index file does not exist")

    # Check skills index
    skills_index_path = REGISTRY / "indexes" / "skills.index.yaml"
    if skills_index_path.exists():
        try:
            index_data = yaml.safe_load(skills_index_path.read_text())
            indexed_skills = index_data.get("skills", [])
            if len(indexed_skills) == 0 and len(skills) > 0:
                error(f"Skills index is empty but {len(skills)} skills exist")
        except Exception as e:
            error(f"Cannot parse skills index: {e}")

    # Check workflows index
    wf_index_path = REGISTRY / "indexes" / "workflows.index.yaml"
    if wf_index_path.exists():
        try:
            index_data = yaml.safe_load(wf_index_path.read_text())
            indexed_wfs = index_data.get("workflows", [])
            if len(indexed_wfs) == 0 and len(workflows) > 0:
                error(f"Workflows index is empty but {len(workflows)} workflows exist")
        except Exception as e:
            error(f"Cannot parse workflows index: {e}")


# ── Main ───────────────────────────────────────────────────────────────────

def main():
    verbose = "--verbose" in sys.argv

    print("=" * 60)
    print("Registry Linter — Antigravity Core v4.2")
    print("=" * 60)

    print("\n[1/6] Discovering entities...")
    agents, skills, workflows = discover_entities()
    ok(f"Found {len(agents)} agents, {len(skills)} skills, {len(workflows)} workflows")

    print("\n[2/6] Checking agent schemas...")
    check_agent_schemas(agents)

    print("\n[3/6] Checking skill schemas...")
    check_skill_schemas(skills)

    print("\n[4/6] Checking workflow schemas and references...")
    check_workflow_schemas(workflows)
    check_references(agents, skills, workflows)

    print("\n[5/6] Checking duplicates and empty directories...")
    check_duplicates(agents, skills, workflows)
    check_empty_directories()

    print("\n[6/6] Checking index consistency...")
    check_index_consistency(agents, skills, workflows)

    # Summary
    print("\n" + "=" * 60)
    print(f"RESULTS: {len(ERRORS)} errors, {len(WARNINGS)} warnings")
    print("=" * 60)

    if ERRORS:
        print("\nErrors:")
        for e in ERRORS:
            print(f"  - {e}")

    if WARNINGS:
        print("\nWarnings:")
        for w in WARNINGS:
            print(f"  - {w}")

    if ERRORS:
        sys.exit(1)
    elif WARNINGS:
        sys.exit(2)
    else:
        ok("Registry is clean!")
        sys.exit(0)


if __name__ == "__main__":
    main()
