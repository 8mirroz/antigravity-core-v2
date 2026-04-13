#!/usr/bin/env python3
"""Bootstrap and sync Obsidian project and curated memory spaces for Antigravity."""

from __future__ import annotations

import argparse
import json
import re
from dataclasses import dataclass
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

import yaml

DEFAULT_STAGE = "discovery"
PROJECTS_ROOT = "AI Projects"
COMMON_VAULT_PATHS = [
    Path(__file__).resolve().parent.parent.parent / "vault",  # project-local vault symlink
    Path("~/antigravity-vault").expanduser(),
    Path("~/projects").expanduser(),
    Path("~/Documents").expanduser(),
    Path("~/Downloads").expanduser(),
]
STAGE_FILE_MAP = {
    "discovery": "stage-01-discovery.md",
    "design": "stage-02-design.md",
    "build": "stage-03-build.md",
    "verify": "stage-04-verify.md",
    "release": "stage-05-release.md",
}
AGENT_FILES = {
    "orchestrator": "orchestrator.md",
    "engineer": "engineer.md",
    "reviewer": "reviewer.md",
    "council": "council.md",
}
DEFAULT_CANONICAL_NOTES: dict[str, tuple[str, str, str]] = {
    "00_System/Memory_Architecture.md": ("canonical_note", "system", "# Memory Architecture\n\nCurated durable knowledge layer for Antigravity.\n"),
    "00_System/Source_of_Truth_Policy.md": ("canonical_note", "system", "# Source Of Truth Policy\n\nRepo rules remain canonical for execution.\n"),
    "01_Workspace/Workspace_Standard.md": ("canonical_note", "workspace", "# Workspace Standard\n\nObsidian mirrors curated knowledge only.\n"),
    "02_Agents/Memory_Policies/Agent_Memory_Write_Policy.md": ("playbook", "agent", "# Agent Memory Write Policy\n\nWrite only durable curated knowledge into canonical notes.\n"),
    "02_Agents/Memory_Policies/Agent_Memory_Read_Policy.md": ("playbook", "agent", "# Agent Memory Read Policy\n\nRead repo canon first, then runtime memory, then Obsidian.\n"),
    "03_Memory/Memory_Taxonomy.md": ("canonical_note", "system", "# Memory Taxonomy\n\nWorking, episodic, semantic, graph and curated knowledge layers.\n"),
    "03_Memory/Consolidation_Rules.md": ("playbook", "procedure", "# Consolidation Rules\n\nCandidate memories must be reviewed before promotion.\n"),
    "06_Procedures/Debugging_Playbooks/Canonical_Debugging_Flow.md": ("playbook", "procedure", "# Canonical Debugging Flow\n\nUse structured debugging and durable retrospectives.\n"),
    "07_Lessons/Successful_Patterns/Validated_Stacks.md": ("canonical_note", "research", "# Validated Stacks\n\nKeep only validated stack combinations and rationale.\n"),
    "10_Maps/MOCs/Antigravity_Knowledge_Map.md": ("moc", "system", "# Antigravity Knowledge Map\n\nEntry point for curated strategic knowledge.\n"),
}
SCOPE_DIRECTORY_MAP = {
    "system": "00_System",
    "workspace": "01_Workspace",
    "agent": "02_Agents",
    "procedure": "06_Procedures",
    "research": "05_Research",
    "user": "08_Personalization",
    "project": "04_Projects",
}


@dataclass
class ObsidianConfig:
    enabled: bool
    vault_root: str
    system_root: str
    project_root: str
    inbox_root: str
    index_output: str
    allowed_note_types: list[str]
    candidate_note_type: str
    major_note_types: list[str]
    required_frontmatter_fields: list[str]
    governance_statuses: list[str]
    review_cycles: list[str]
    default_owner: str
    default_status: str
    default_review_cycle: str
    canonical_notes: list[str]

    def system_root_path(self, vault_path: Path) -> Path:
        return vault_path / self.system_root

    def project_root_path(self, vault_path: Path) -> Path:
        return vault_path / self.project_root

    def inbox_root_path(self, vault_path: Path) -> Path:
        return vault_path / self.inbox_root

    def index_output_path(self, repo_root: Path) -> Path:
        return repo_root / self.index_output


@dataclass
class ProjectContext:
    vault_path: Path
    project_slug: str
    project_title: str
    project_root: str | None
    status: str
    stage: str
    project_root_rel: str = PROJECTS_ROOT

    @property
    def project_path(self) -> Path:
        return self.vault_path / self.project_root_rel / self.project_slug


def repo_root() -> Path:
    return Path(__file__).resolve().parents[1]


def now_iso() -> str:
    return datetime.now(timezone.utc).astimezone().replace(microsecond=0).isoformat()


def utc_date() -> str:
    return datetime.now(timezone.utc).date().isoformat()


def slugify(value: str) -> str:
    slug = re.sub(r"[^a-z0-9]+", "-", value.lower()).strip("-")
    if not slug:
        raise ValueError("project slug is empty after normalization")
    return slug


def sanitize_note_stem(value: str) -> str:
    stem = re.sub(r"[^A-Za-z0-9_ -]+", "", value).strip().replace(" ", "_")
    return stem or "Untitled_Note"


def read_text(path: Path) -> str:
    return path.read_text(encoding="utf-8") if path.exists() else ""


def write_text(path: Path, content: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(content.rstrip() + "\n", encoding="utf-8")


def append_log(path: Path, heading: str, body: str) -> None:
    stamp = now_iso()
    current = read_text(path).rstrip()
    entry = f"\n\n## {heading} | {stamp}\n\n{body.strip()}\n"
    write_text(path, current + entry if current else entry.lstrip())


def replace_marked_block(content: str, marker: str, body: str) -> str:
    start = f"<!-- {marker}:START -->"
    end = f"<!-- {marker}:END -->"
    replacement = f"{start}\n{body.rstrip()}\n{end}"
    pattern = re.compile(re.escape(start) + r".*?" + re.escape(end), re.S)
    if pattern.search(content):
        return pattern.sub(replacement, content, count=1)
    suffix = "\n\n" if content and not content.endswith("\n\n") else ""
    return content + suffix + replacement + "\n"


def find_active_obsidian_vault() -> Path | None:
    config = Path("~/Library/Application Support/obsidian/obsidian.json").expanduser()
    if not config.exists():
        return None
    try:
        data = json.loads(config.read_text(encoding="utf-8"))
    except json.JSONDecodeError:
        return None

    vaults = data.get("vaults", {})
    if not isinstance(vaults, dict):
        return None

    ranked: list[tuple[int, Path]] = []
    for item in vaults.values():
        if not isinstance(item, dict):
            continue
        raw_path = item.get("path")
        if not raw_path:
            continue
        path = Path(raw_path).expanduser()
        if not path.exists():
            continue
        score = int(bool(item.get("open"))) * 10 + int(item.get("ts", 0))
        ranked.append((score, path))

    if not ranked:
        return None

    ranked.sort(key=lambda item: item[0], reverse=True)
    return ranked[0][1]


def discover_vault(explicit_path: str | None) -> Path:
    candidates: list[Path] = []
    if explicit_path:
        candidates.append(Path(explicit_path).expanduser())

    active = find_active_obsidian_vault()
    if active:
        candidates.append(active)

    candidates.extend(COMMON_VAULT_PATHS)

    seen: set[Path] = set()
    for candidate in candidates:
        candidate = candidate.resolve() if candidate.exists() else candidate.expanduser()
        if candidate in seen:
            continue
        seen.add(candidate)
        if (candidate / ".obsidian").exists():
            return candidate

    for root in COMMON_VAULT_PATHS:
        if not root.exists():
            continue
        for path in root.rglob(".obsidian"):
            return path.parent

    raise FileNotFoundError("No Obsidian vault found. Create one or pass --vault-path.")


def load_obsidian_config() -> ObsidianConfig:
    path = repo_root() / "configs/orchestrator/obsidian_memory.yaml"
    raw = yaml.safe_load(path.read_text(encoding="utf-8")) or {}
    taxonomy = raw.get("taxonomy") or {}
    frontmatter = raw.get("frontmatter") or {}
    governance = raw.get("governance") or {}
    paths = raw.get("paths") or {}
    return ObsidianConfig(
        enabled=bool(raw.get("enabled", True)),
        vault_root=str(raw.get("vault_root") or "Antigravity-Vault"),
        system_root=str(raw.get("system_root") or "Antigravity-Vault"),
        project_root=str(raw.get("project_root") or PROJECTS_ROOT),
        inbox_root=str(raw.get("inbox_root") or "Antigravity-Vault/09_Inbox"),
        index_output=str(raw.get("index_output") or ".agent/memory/obsidian/indexes/obsidian_notes_index.json"),
        allowed_note_types=list(taxonomy.get("allowed_note_types") or []),
        candidate_note_type=str(taxonomy.get("candidate_note_type") or "candidate_memory"),
        major_note_types=list(taxonomy.get("major_note_types") or []),
        required_frontmatter_fields=list(frontmatter.get("required_fields") or []),
        governance_statuses=list(governance.get("statuses") or []),
        review_cycles=list(governance.get("review_cycles") or []),
        default_owner=str(governance.get("default_owner") or "core"),
        default_status=str(governance.get("default_status") or "draft"),
        default_review_cycle=str(governance.get("default_review_cycle") or "monthly"),
        canonical_notes=list(paths.get("canonical_notes") or []),
    )


def simple_template(title: str, emoji: str, body: str) -> str:
    return f"# {emoji} {title}\n\n{body.strip()}\n"


def overview_template(context: ProjectContext, goal: str, users: str, scope: str, constraints: str) -> str:
    repo_line = f"- Repo Root: `{context.project_root}`" if context.project_root else "- Repo Root: `not-linked-yet`"
    snapshot = "\n".join(
        [
            f"- Project Slug: `{context.project_slug}`",
            f"- Status: `{context.status}`",
            f"- Current Stage: `{context.stage}`",
            f"- Last Sync: `{now_iso()}`",
            f"- Vault Path: `{context.vault_path}`",
        ]
    )
    links = "\n".join(
        [
            repo_line,
            "- Canonical Human Memory: `Obsidian`",
            "- Canonical Runtime Memory: `Antigravity/MCP/runtime layers`",
        ]
    )
    return f"""# 🚀 {context.project_title}

## 📌 Snapshot
<!-- SNAPSHOT:START -->
{snapshot}
<!-- SNAPSHOT:END -->

## 🎯 Goal
<!-- GOAL:START -->
{goal}
<!-- GOAL:END -->

## 👥 Users
<!-- USERS:START -->
{users}
<!-- USERS:END -->

## 📦 Scope
<!-- SCOPE:START -->
{scope}
<!-- SCOPE:END -->

## ⚠️ Constraints
<!-- CONSTRAINTS:START -->
{constraints}
<!-- CONSTRAINTS:END -->

## 🔗 Links
<!-- LINKS:START -->
{links}
<!-- LINKS:END -->
"""


def stage_template(stage: str) -> str:
    return f"""# 🧭 Stage: {stage}

## 🎯 Goal
TBD

## ✅ Entry Criteria
- TBD

## 🔨 Current Work
- TBD

## ⛔ Blockers
- None recorded

## 🚪 Exit Criteria
- TBD

## ➡️ Next Stage
- TBD
"""


def default_frontmatter(config: ObsidianConfig, *, note_type: str, scope: str, status: str | None, owner: str | None) -> dict[str, Any]:
    return {
        "type": note_type,
        "scope": scope,
        "status": status or config.default_status,
        "confidence": "high" if note_type in {"canonical_note", "decision", "moc"} else "medium",
        "source": ["manual_review"],
        "created": utc_date(),
        "updated": utc_date(),
        "owner": owner or config.default_owner,
        "tags": ["antigravity", "obsidian-memory"],
        "related": [],
        "supersedes": [],
        "review_cycle": config.default_review_cycle,
        "sensitivity": "internal",
    }


def render_frontmatter(frontmatter: dict[str, Any]) -> str:
    return "---\n" + yaml.safe_dump(frontmatter, sort_keys=False, allow_unicode=True).strip() + "\n---\n"


def render_note(frontmatter: dict[str, Any], body: str) -> str:
    return render_frontmatter(frontmatter) + "\n" + body.strip() + "\n"


def parse_frontmatter(content: str) -> tuple[dict[str, Any], str]:
    if not content.startswith("---\n"):
        return {}, content
    end = content.find("\n---\n", 4)
    if end == -1:
        return {}, content
    raw = content[4:end]
    body = content[end + 5 :].lstrip()
    try:
        data = yaml.safe_load(raw) or {}
    except yaml.YAMLError:
        data = {}
    return data if isinstance(data, dict) else {}, body


def ensure_structure(context: ProjectContext, goal: str, users: str, scope: str, constraints: str) -> dict[str, str]:
    project_path = context.project_path
    directories = [
        project_path / "01-planning",
        project_path / "02-stages",
        project_path / "03-research",
        project_path / "04-memory",
        project_path / "05-reports",
        project_path / "06-agents",
    ]
    for directory in directories:
        directory.mkdir(parents=True, exist_ok=True)

    files: dict[Path, str] = {
        project_path / "00-overview.md": overview_template(context, goal, users, scope, constraints),
        project_path / "01-planning" / "roadmap.md": simple_template("Roadmap", "🗺️", "## 🎯 Milestones\n- TBD"),
        project_path / "01-planning" / "current-plan.md": simple_template("Current Plan", "📋", "## ✅ Active Focus\n- TBD"),
        project_path / "01-planning" / "backlog.md": simple_template("Backlog", "🧾", "## 🧩 Candidate Tasks\n- TBD"),
        project_path / "03-research" / "notes.md": simple_template("Research Notes", "🔎", "## 📝 Notes\n- TBD"),
        project_path / "03-research" / "sources.md": simple_template("Sources", "📚", "## 🔗 Sources\n- TBD"),
        project_path / "03-research" / "decisions.md": simple_template("Decisions", "⚖️", "## ✅ Validated Decisions\n- TBD"),
        project_path / "04-memory" / "durable-context.md": simple_template("Durable Context", "🧠", "## ✅ Stable Facts\n- TBD"),
        project_path / "04-memory" / "agent-handoffs.md": simple_template("Agent Handoffs", "🤝", "## 🔁 Handoff Log\n- TBD"),
        project_path / "04-memory" / "lessons-learned.md": simple_template("Lessons Learned", "📈", "## 💡 Learnings\n- TBD"),
        project_path / "05-reports" / "status-report.md": simple_template("Status Report", "📊", "## 📌 Current Status\n- Initialized"),
        project_path / "05-reports" / "audit-report.md": simple_template("Audit Report", "🛡️", "## 🔍 Audit Notes\n- TBD"),
        project_path / "05-reports" / "retrospective.md": simple_template("Retrospective", "🪞", "## 🔄 Retro Notes\n- TBD"),
    }
    files[project_path / "02-stages" / STAGE_FILE_MAP[context.stage]] = stage_template(context.stage)

    for role, filename in AGENT_FILES.items():
        files[project_path / "06-agents" / filename] = simple_template(
            f"{role.title()} Context",
            "🤖",
            f"## 🎯 Role\n- {role}\n\n## 📌 Current Context\n- TBD",
        )

    created: dict[str, str] = {}
    for path, content in files.items():
        if not path.exists():
            write_text(path, content)
            created[str(path)] = "created"
    return created


def update_overview(
    context: ProjectContext,
    goal: str | None,
    users: str | None,
    scope: str | None,
    constraints: str | None,
) -> None:
    path = context.project_path / "00-overview.md"
    content = read_text(path)
    snapshot = "\n".join(
        [
            f"- Project Slug: `{context.project_slug}`",
            f"- Status: `{context.status}`",
            f"- Current Stage: `{context.stage}`",
            f"- Last Sync: `{now_iso()}`",
            f"- Vault Path: `{context.vault_path}`",
        ]
    )
    links = "\n".join(
        [
            f"- Repo Root: `{context.project_root}`" if context.project_root else "- Repo Root: `not-linked-yet`",
            "- Canonical Human Memory: `Obsidian`",
            "- Canonical Runtime Memory: `Antigravity/MCP/runtime layers`",
        ]
    )
    content = replace_marked_block(content, "SNAPSHOT", snapshot)
    content = replace_marked_block(content, "LINKS", links)
    if goal:
        content = replace_marked_block(content, "GOAL", goal)
    if users:
        content = replace_marked_block(content, "USERS", users)
    if scope:
        content = replace_marked_block(content, "SCOPE", scope)
    if constraints:
        content = replace_marked_block(content, "CONSTRAINTS", constraints)
    write_text(path, content)


def sync_project(
    context: ProjectContext,
    plan_file: str | None,
    report_file: str | None,
    research_note: str | None,
    decision_note: str | None,
    handoff_note: str | None,
    agent_role: str | None,
) -> None:
    update_overview(context, None, None, None, None)

    stage_filename = STAGE_FILE_MAP.get(context.stage)
    if stage_filename:
        stage_path = context.project_path / "02-stages" / stage_filename
        if not stage_path.exists():
            write_text(stage_path, stage_template(context.stage))

    if plan_file:
        plan_path = Path(plan_file).expanduser()
        append_log(context.project_path / "01-planning" / "current-plan.md", "📋 Synced Plan", plan_path.read_text(encoding="utf-8"))

    if report_file:
        report_path = Path(report_file).expanduser()
        append_log(context.project_path / "05-reports" / "status-report.md", "📊 Synced Report", report_path.read_text(encoding="utf-8"))

    if research_note:
        append_log(context.project_path / "03-research" / "notes.md", "🔎 Research Update", research_note)

    if decision_note:
        append_log(context.project_path / "03-research" / "decisions.md", "⚖️ Decision", decision_note)
        append_log(context.project_path / "04-memory" / "durable-context.md", "🧠 Durable Fact", decision_note)

    if handoff_note:
        append_log(context.project_path / "04-memory" / "agent-handoffs.md", "🤝 Handoff", handoff_note)
        if agent_role and agent_role in AGENT_FILES:
            append_log(context.project_path / "06-agents" / AGENT_FILES[agent_role], "🤖 Role Update", handoff_note)


def ensure_global_structure(config: ObsidianConfig, vault_path: Path) -> dict[str, str]:
    root = config.system_root_path(vault_path)
    created: dict[str, str] = {}
    for relative in config.canonical_notes or list(DEFAULT_CANONICAL_NOTES):
        note_path = root / relative
        if note_path.exists():
            continue
        note_type, scope, body = DEFAULT_CANONICAL_NOTES.get(relative, ("canonical_note", "system", f"# {note_path.stem}\n"))
        frontmatter = default_frontmatter(config, note_type=note_type, scope=scope, status="active", owner=config.default_owner)
        frontmatter["status"] = "active"
        frontmatter["tags"] = ["antigravity", "obsidian-memory", scope, note_type]
        write_text(note_path, render_note(frontmatter, body))
        created[str(note_path)] = "created"

    for rel in (
        "00_System",
        "01_Workspace",
        "02_Agents/Agent_Roles",
        "02_Agents/Agent_Profiles",
        "02_Agents/Agent_Playbooks",
        "02_Agents/Multi_Agent_Patterns",
        "02_Agents/Handoffs",
        "02_Agents/Failure_Recovery",
        "02_Agents/Memory_Policies",
        "03_Memory",
        "04_Projects",
        "05_Research/Tools",
        "05_Research/Models",
        "05_Research/Frameworks",
        "05_Research/MCP",
        "05_Research/Repositories",
        "05_Research/Benchmarks",
        "05_Research/Comparisons",
        "05_Research/Design_Patterns",
        "06_Procedures/Coding_Playbooks",
        "06_Procedures/Debugging_Playbooks",
        "06_Procedures/Deployment_Playbooks",
        "06_Procedures/Design_Playbooks",
        "06_Procedures/Review_Checklists",
        "06_Procedures/QA_Checklists",
        "06_Procedures/Evaluation_Playbooks",
        "07_Lessons/Mistakes",
        "07_Lessons/Successful_Patterns",
        "07_Lessons/Anti_Patterns",
        "07_Lessons/Retrospectives",
        "07_Lessons/Decision_Reviews",
        "08_Personalization",
        "09_Inbox/Raw_Imports",
        "09_Inbox/Candidate_Memories",
        "09_Inbox/To_Review",
        "10_Maps/MOCs",
        "10_Maps/Entity_Maps",
        "10_Maps/Topic_Maps",
        "10_Maps/Project_Maps",
    ):
        (root / rel).mkdir(parents=True, exist_ok=True)
    return created


def note_path_for_scope(
    config: ObsidianConfig,
    vault_path: Path,
    *,
    scope: str,
    note_slug: str,
    project_slug: str | None,
) -> Path:
    if scope == "project":
        if not project_slug:
            raise ValueError("project scope requires --project-slug")
        return config.system_root_path(vault_path) / "04_Projects" / slugify(project_slug) / f"{note_slug}.md"
    directory = SCOPE_DIRECTORY_MAP.get(scope, "09_Inbox")
    return config.system_root_path(vault_path) / directory / f"{note_slug}.md"


def sync_curated_note(
    config: ObsidianConfig,
    vault_path: Path,
    *,
    note_type: str,
    scope: str,
    title: str,
    body: str,
    note_slug: str | None,
    status: str | None,
    owner: str | None,
    review_cycle: str | None,
    tags: list[str],
    related: list[str],
    supersedes: list[str],
    project_slug: str | None,
) -> Path:
    if note_type not in config.allowed_note_types:
        raise ValueError(f"Unsupported note type: {note_type}")
    resolved_status = status or config.default_status
    if resolved_status not in config.governance_statuses:
        raise ValueError(f"Unsupported status: {resolved_status}")
    resolved_review = review_cycle or config.default_review_cycle
    if resolved_review not in config.review_cycles:
        raise ValueError(f"Unsupported review cycle: {resolved_review}")
    slug = note_slug or sanitize_note_stem(title)
    path = note_path_for_scope(config, vault_path, scope=scope, note_slug=slug, project_slug=project_slug)
    current_frontmatter, _ = parse_frontmatter(read_text(path))
    frontmatter = default_frontmatter(config, note_type=note_type, scope=scope, status=resolved_status, owner=owner)
    frontmatter["title"] = title
    frontmatter["status"] = resolved_status
    frontmatter["review_cycle"] = resolved_review
    frontmatter["updated"] = utc_date()
    frontmatter["tags"] = sorted(set(frontmatter["tags"] + tags + [scope, note_type]))
    frontmatter["related"] = related
    frontmatter["supersedes"] = supersedes
    if current_frontmatter.get("created"):
        frontmatter["created"] = current_frontmatter["created"]
    if project_slug:
        frontmatter["project_slug"] = slugify(project_slug)
    write_text(path, render_note(frontmatter, body if body.strip() else f"# {title}\n"))
    return path


def capture_candidate_memory(
    config: ObsidianConfig,
    vault_path: Path,
    *,
    title: str,
    body: str,
    scope: str,
    project_slug: str | None,
    source: str,
    note_slug: str | None,
) -> Path:
    slug = note_slug or sanitize_note_stem(title)
    directory = config.inbox_root_path(vault_path) / "Candidate_Memories"
    if project_slug:
        directory = directory / slugify(project_slug)
    path = directory / f"{slug}.md"
    frontmatter = default_frontmatter(config, note_type=config.candidate_note_type, scope=scope, status="draft", owner=config.default_owner)
    frontmatter["title"] = title
    frontmatter["source"] = [source]
    frontmatter["project_slug"] = slugify(project_slug) if project_slug else None
    write_text(path, render_note(frontmatter, body))
    return path


def governance_valid(config: ObsidianConfig, frontmatter: dict[str, Any]) -> bool:
    if frontmatter.get("type") in config.major_note_types:
        for field in ("owner", "status", "review_cycle"):
            if not frontmatter.get(field):
                return False
    return True


def build_index(config: ObsidianConfig, vault_path: Path) -> dict[str, Any]:
    root = repo_root()
    output = config.index_output_path(root)
    output.parent.mkdir(parents=True, exist_ok=True)
    notes: list[dict[str, Any]] = []
    scan_roots = [
        ("global", config.system_root_path(vault_path)),
        ("project", config.project_root_path(vault_path)),
    ]
    for lane, scan_root in scan_roots:
        if not scan_root.exists():
            continue
        for path in sorted(scan_root.rglob("*.md")):
            content = read_text(path)
            frontmatter, body = parse_frontmatter(content)
            title_match = re.search(r"^#\s+(.+)$", body, re.M)
            title = str(frontmatter.get("title") or (title_match.group(1).strip() if title_match else path.stem))
            tags = [str(tag) for tag in (frontmatter.get("tags") or []) if str(tag)]
            related = [str(item) for item in (frontmatter.get("related") or []) if str(item)]
            supersedes = [str(item) for item in (frontmatter.get("supersedes") or []) if str(item)]
            status = str(frontmatter.get("status") or "")
            excluded = status in {"archived", "superseded"}
            notes.append(
                {
                    "path": str(path),
                    "path_relative_to_vault": str(path.relative_to(vault_path)),
                    "lane": lane,
                    "title": title,
                    "scope": str(frontmatter.get("scope") or ""),
                    "type": str(frontmatter.get("type") or ""),
                    "status": status,
                    "owner": str(frontmatter.get("owner") or ""),
                    "review_cycle": str(frontmatter.get("review_cycle") or ""),
                    "tags": tags,
                    "related": related,
                    "supersedes": supersedes,
                    "valid_governance": governance_valid(config, frontmatter),
                    "excluded_from_default_retrieval": excluded,
                    "body_excerpt": re.sub(r"\s+", " ", body).strip()[:400],
                    "updated": str(frontmatter.get("updated") or ""),
                }
            )
    payload = {
        "generated_at": now_iso(),
        "vault_path": str(vault_path),
        "system_root": str(config.system_root_path(vault_path)),
        "project_root": str(config.project_root_path(vault_path)),
        "notes": notes,
    }
    output.write_text(json.dumps(payload, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    return {"index_path": str(output), "notes_indexed": len(notes)}


def build_context(args: argparse.Namespace, config: ObsidianConfig) -> ProjectContext:
    project_name = args.project_slug or args.project_name
    if not project_name:
        raise ValueError("Provide --project-slug or --project-name.")

    stage = args.stage or DEFAULT_STAGE
    if stage not in STAGE_FILE_MAP:
        raise ValueError(f"Unsupported stage: {stage}")

    return ProjectContext(
        vault_path=discover_vault(args.vault_path),
        project_slug=slugify(project_name),
        project_title=args.project_title or project_name,
        project_root=args.project_root,
        status=args.status or "initialized",
        stage=stage,
        project_root_rel=config.project_root,
    )


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Bootstrap and sync Obsidian project and curated memory.")
    subparsers = parser.add_subparsers(dest="command", required=True)

    project_commands = []
    for name, help_text in (
        ("init", "Initialize an Obsidian project memory space."),
        ("init-project", "Initialize an Obsidian project memory space."),
        ("sync", "Sync planning/report/memory artifacts into Obsidian."),
    ):
        subparser = subparsers.add_parser(name, help=help_text)
        subparser.add_argument("--project-slug")
        subparser.add_argument("--project-name")
        subparser.add_argument("--project-title")
        subparser.add_argument("--project-root")
        subparser.add_argument("--vault-path")
        subparser.add_argument("--status")
        subparser.add_argument("--stage", default=DEFAULT_STAGE, choices=sorted(STAGE_FILE_MAP))
        subparser.add_argument("--json", action="store_true")
        project_commands.append(subparser)

    project_commands[0].add_argument("--goal", default="TBD")
    project_commands[0].add_argument("--users", default="TBD")
    project_commands[0].add_argument("--scope", default="TBD")
    project_commands[0].add_argument("--constraints", default="TBD")
    project_commands[1].add_argument("--goal", default="TBD")
    project_commands[1].add_argument("--users", default="TBD")
    project_commands[1].add_argument("--scope", default="TBD")
    project_commands[1].add_argument("--constraints", default="TBD")

    project_commands[2].add_argument("--plan-file")
    project_commands[2].add_argument("--report-file")
    project_commands[2].add_argument("--research-note")
    project_commands[2].add_argument("--decision-note")
    project_commands[2].add_argument("--handoff-note")
    project_commands[2].add_argument("--agent-role", choices=sorted(AGENT_FILES))

    init_global = subparsers.add_parser("init-global", help="Initialize the global curated Obsidian vault structure.")
    init_global.add_argument("--vault-path")
    init_global.add_argument("--json", action="store_true")

    sync_curated = subparsers.add_parser("sync-curated", help="Create or update a curated durable note.")
    sync_curated.add_argument("--vault-path")
    sync_curated.add_argument("--note-type", required=True)
    sync_curated.add_argument("--scope", required=True)
    sync_curated.add_argument("--title", required=True)
    sync_curated.add_argument("--body")
    sync_curated.add_argument("--body-file")
    sync_curated.add_argument("--note-slug")
    sync_curated.add_argument("--status")
    sync_curated.add_argument("--owner")
    sync_curated.add_argument("--review-cycle")
    sync_curated.add_argument("--tag", action="append", default=[])
    sync_curated.add_argument("--related", action="append", default=[])
    sync_curated.add_argument("--supersedes", action="append", default=[])
    sync_curated.add_argument("--project-slug")
    sync_curated.add_argument("--json", action="store_true")

    capture_candidate = subparsers.add_parser("capture-candidate", help="Capture candidate memory into the Obsidian inbox.")
    capture_candidate.add_argument("--vault-path")
    capture_candidate.add_argument("--title", required=True)
    capture_candidate.add_argument("--body")
    capture_candidate.add_argument("--body-file")
    capture_candidate.add_argument("--scope", default="system")
    capture_candidate.add_argument("--source", default="manual_capture")
    capture_candidate.add_argument("--project-slug")
    capture_candidate.add_argument("--note-slug")
    capture_candidate.add_argument("--json", action="store_true")

    build_idx = subparsers.add_parser("build-index", help="Build a lightweight metadata index for curated retrieval.")
    build_idx.add_argument("--vault-path")
    build_idx.add_argument("--json", action="store_true")

    return parser.parse_args()


def _body_from_args(args: argparse.Namespace) -> str:
    if getattr(args, "body_file", None):
        return Path(args.body_file).expanduser().read_text(encoding="utf-8")
    return str(getattr(args, "body", "") or "")


def main() -> int:
    args = parse_args()
    config = load_obsidian_config()

    if not config.enabled:
        raise SystemExit("Obsidian knowledge layer is disabled in config.")

    summary: dict[str, Any]
    if args.command in {"init", "init-project", "sync"}:
        context = build_context(args, config)
        if args.command in {"init", "init-project"}:
            created = ensure_structure(context, args.goal, args.users, args.scope, args.constraints)
            update_overview(context, args.goal, args.users, args.scope, args.constraints)
        else:
            created = ensure_structure(context, "TBD", "TBD", "TBD", "TBD")
            sync_project(
                context=context,
                plan_file=args.plan_file,
                report_file=args.report_file,
                research_note=args.research_note,
                decision_note=args.decision_note,
                handoff_note=args.handoff_note,
                agent_role=args.agent_role,
            )

        summary = {
            "command": args.command,
            "vault_path": str(context.vault_path),
            "project_slug": context.project_slug,
            "project_title": context.project_title,
            "project_path": str(context.project_path),
            "created_files": created,
            "stage": context.stage,
            "status": context.status,
        }
    elif args.command == "init-global":
        vault_path = discover_vault(args.vault_path)
        created = ensure_global_structure(config, vault_path)
        summary = {
            "command": args.command,
            "vault_path": str(vault_path),
            "system_root": str(config.system_root_path(vault_path)),
            "created_files": created,
        }
    elif args.command == "sync-curated":
        vault_path = discover_vault(args.vault_path)
        note_path = sync_curated_note(
            config,
            vault_path,
            note_type=args.note_type,
            scope=args.scope,
            title=args.title,
            body=_body_from_args(args),
            note_slug=args.note_slug,
            status=args.status,
            owner=args.owner,
            review_cycle=args.review_cycle,
            tags=list(args.tag or []),
            related=list(args.related or []),
            supersedes=list(args.supersedes or []),
            project_slug=args.project_slug,
        )
        summary = {
            "command": args.command,
            "vault_path": str(vault_path),
            "note_path": str(note_path),
        }
    elif args.command == "capture-candidate":
        vault_path = discover_vault(args.vault_path)
        note_path = capture_candidate_memory(
            config,
            vault_path,
            title=args.title,
            body=_body_from_args(args),
            scope=args.scope,
            project_slug=args.project_slug,
            source=args.source,
            note_slug=args.note_slug,
        )
        summary = {
            "command": args.command,
            "vault_path": str(vault_path),
            "candidate_path": str(note_path),
        }
    elif args.command == "build-index":
        vault_path = discover_vault(args.vault_path)
        result = build_index(config, vault_path)
        summary = {
            "command": args.command,
            "vault_path": str(vault_path),
            **result,
        }
    else:
        raise ValueError(f"Unsupported command: {args.command}")

    if getattr(args, "json", False):
        print(json.dumps(summary, ensure_ascii=False, indent=2))
    else:
        for key, value in summary.items():
            print(f"{key}={value}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
