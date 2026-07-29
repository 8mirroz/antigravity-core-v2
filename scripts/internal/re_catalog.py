import os
import json
import yaml
import re
import sys
import argparse
from pathlib import Path

import hashlib

class RepoCataloger:
    """Indexes skills, rules, and workflows into a unified catalog."""
    
    def __init__(self, root_dir):
        self.root = Path(root_dir)
        self.catalog = {
            "state_hash": "",
            "skills": [],
            "rules": [],
            "workflows": [],
            "configs": [],
            "docs": [],
            "wiki": [],
            "validation": {
                "missing_paths": [],
                "stale_docs": []
            }
        }
        
    def get_current_state_hash(self):
        """Calculates a quick hash of the directories we track."""
        paths = [
            ".agent/skills",
            ".agent/workflows",
            "configs/rules",
            "configs/global",
            "configs/vertical_packs",
            "configs/tooling/wiki_core.yaml",
            "docs/ki",
            "brain/experience",
            "repos/data/knowledge/knowledge/wiki-core/wiki",
            "repos/data/knowledge/knowledge/wiki-core/.skills",
        ]
        content = ""
        for p in paths:
            dir_path = self.root / p
            if dir_path.is_file():
                mtime = os.path.getmtime(dir_path)
                rel_p = str(dir_path.relative_to(self.root))
                content += f"{rel_p}:{mtime}|"
            elif dir_path.exists():
                for root, _, files in os.walk(dir_path):
                    for f in sorted(files):
                        file_p = Path(root) / f
                        mtime = os.path.getmtime(file_p)
                        rel_p = str(file_p.relative_to(self.root))
                        content += f"{rel_p}:{mtime}|"
        return hashlib.md5(content.encode()).hexdigest()
        
    def scan_skills(self):
        # Scan .agent/skills and configs/skills
        skill_paths = [self.root / ".agent/skills", self.root / "configs/skills"]
        for p in skill_paths:
            if not p.exists(): continue
            for root, _, files in os.walk(p):
                if "SKILL.md" in files:
                    skill_file = Path(root) / "SKILL.md"
                    meta = self._parse_md_yaml(skill_file)
                    if meta:
                        self.catalog["skills"].append({
                            "name": meta.get("name", skill_file.parent.name),
                            "path": str(skill_file.relative_to(self.root)),
                            "triggers": meta.get("triggers", []),
                            "description": meta.get("description", "")
                        })

    def scan_rules(self):
        # Prefer machine manifest; fallback to legacy filesystem scan.
        registry_path = self.root / "configs/rules/rules.registry.yaml"
        if registry_path.exists():
            try:
                raw = yaml.safe_load(registry_path.read_text(encoding="utf-8"))
                entries = raw.get("entries", []) if isinstance(raw, dict) else []
                if isinstance(entries, list):
                    sorted_entries = sorted(
                        [row for row in entries if isinstance(row, dict)],
                        key=lambda row: int(row.get("priority", 9999)),
                    )
                    for row in sorted_entries:
                        path_value = str(row.get("path", "")).strip()
                        if not path_value:
                            continue
                        if str(row.get("status", "active")).lower() not in {"active", "experimental"}:
                            continue
                        type_value = "global" if path_value == "RULES.md" else "domain_rule"
                        self.catalog["rules"].append({
                            "name": str(row.get("id") or Path(path_value).stem),
                            "path": path_value,
                            "type": type_value,
                            "role": row.get("role"),
                            "layer": row.get("layer"),
                            "priority": row.get("priority"),
                            "required": row.get("required"),
                            "status": row.get("status"),
                            "source_of_truth": row.get("source_of_truth"),
                        })
                    return
            except Exception:
                pass

        # Legacy fallback: scan configs/rules and root RULES.md
        rules_p = self.root / "configs/rules"
        if rules_p.exists():
            for f in rules_p.glob("*.md"):
                self.catalog["rules"].append({
                    "name": f.stem,
                    "path": str(f.relative_to(self.root)),
                    "type": "domain_rule"
                })
        if (self.root / "RULES.md").exists():
            self.catalog["rules"].append({
                "name": "GLOBAL_RULES",
                "path": "RULES.md",
                "type": "global"
            })

    def scan_workflows(self):
        # Scan .agent/workflows
        wf_p = self.root / ".agent/workflows"
        if wf_p.exists():
            for f in wf_p.glob("*.md"):
                meta = self._parse_md_yaml(f)
                self.catalog["workflows"].append({
                    "name": f.stem,
                    "path": str(f.relative_to(self.root)),
                    "description": meta.get("description", "") if meta else ""
                })

    def scan_configs(self):
        # Scan configs/tooling, configs/global, configs/vertical_packs
        config_paths = [
            (self.root / "configs/tooling", "tooling"),
            (self.root / "configs/global", "global"),
            (self.root / "configs/vertical_packs", "vertical_pack"),
        ]
        for cf_p, layer in config_paths:
            if not cf_p.exists():
                continue
            for f in cf_p.glob("*"):
                if f.suffix in [".json", ".yaml", ".yml", ".md"]:
                    self.catalog["configs"].append({
                        "name": f.stem,
                        "path": str(f.relative_to(self.root)),
                        "ext": f.suffix,
                        "layer": layer
                    })

    def scan_docs(self):
        # Scan repo-local KI docs for progressive disclosure context packs.
        docs_p = self.root / "docs/ki"
        if not docs_p.exists():
            return
        for f in sorted(docs_p.glob("*.md")):
            title, status, description = self._parse_doc_summary(f)
            row = {
                "name": f.stem,
                "title": title,
                "path": str(f.relative_to(self.root)),
                "status": status,
                "description": description
            }
            self.catalog["docs"].append(row)
            if status in {"stale", "deprecated", "outdated"}:
                self.catalog["validation"]["stale_docs"].append(row)

    def scan_wiki_core(self):
        wiki_p = self.root / "repos/data/knowledge/knowledge/wiki-core/wiki"
        if not wiki_p.exists():
            return
        for f in sorted(wiki_p.rglob("*.md")):
            title, status, description = self._parse_doc_summary(f)
            self.catalog["wiki"].append({
                "name": f.stem,
                "title": title,
                "path": str(f.relative_to(self.root)),
                "status": status,
                "description": description,
                "layer": "wiki-core"
            })

    def validate_paths(self):
        # Keep generated Atlas/catalog links mechanically checkable.
        missing = []
        for category in ("skills", "rules", "workflows", "configs", "docs", "wiki", "experience"):
            for row in self.catalog.get(category, []):
                rel = row.get("path") if isinstance(row, dict) else None
                if rel and not (self.root / rel).exists():
                    missing.append({"category": category, "path": rel})
        self.catalog["validation"]["missing_paths"] = missing

    def _parse_md_yaml(self, path):
        try:
            content = path.read_text(encoding="utf-8")
            match = re.search(r'^---\s*\n(.*?)\n---\s*\n', content, re.DOTALL)
            if match:
                return yaml.safe_load(match.group(1))
        except Exception: pass
        return None

    def _parse_doc_summary(self, path):
        title = path.stem
        status = "unknown"
        description = ""
        try:
            lines = path.read_text(encoding="utf-8").splitlines()
        except Exception:
            return title, status, description
        in_frontmatter = bool(lines and lines[0].strip() == "---")
        for idx, line in enumerate(lines[:80]):
            stripped = line.strip()
            if stripped == "---":
                if in_frontmatter and idx > 0:
                    in_frontmatter = False
                continue
            lower = stripped.lower()
            if lower.startswith("status:"):
                status = stripped.split(":", 1)[1].strip().lower() or "unknown"
            if in_frontmatter:
                continue
            if stripped.startswith("# "):
                title = stripped[2:].strip()
            if stripped and not stripped.startswith("#") and not description and not lower.startswith("status:"):
                description = stripped[:220]
            if title != path.stem and description:
                break
        return title, status, description

    def save_catalog(self, output_path):
        os.makedirs(os.path.dirname(output_path), exist_ok=True)
        with open(output_path, "w", encoding="utf-8") as f:
            json.dump(self.catalog, f, indent=2, ensure_ascii=False)
        print(f"Catalog saved to {output_path}")

    def scan_experience(self):
        # Scan brain/experience
        exp_p = self.root / "brain/experience"
        self.catalog["experience"] = []
        if exp_p.exists():
            for f in sorted(exp_p.glob("*.md"), reverse=True)[:10]:
                self.catalog["experience"].append({
                    "name": f.stem,
                    "path": str(f.relative_to(self.root))
                })

    def generate_atlas_md(self, output_path):
        os.makedirs(os.path.dirname(output_path), exist_ok=True)
        md = "# 🗺️ Antigravity Atlas v2 (Adaptive Knowledge Mesh) 🧬⚡\n\n"
        md += "Эта карта объединяет все возможности системы. Всё взаимосвязано и постоянно эволюционирует.\n\n"
        
        md += "## 🧠 Capabilities Matrix (Матрица Возможностей)\n"
        md += "| Capability | Key Assets | Mastery Level |\n"
        md += "| :--- | :--- | :--- |\n"
        md += "| **Frontend & UI** | [[frontend-design]], [[ui-premium]] | 🟢 High |\n"
        md += "| **Architecture** | [[design-system-architect]], [[genesis]] | 🟡 Med |\n"
        md += "| **Logic & Bot** | [[telegram-bot]], [[telegram-miniapp]] | 🟢 High |\n"
        md += "| **Quality & TDD** | [[test-driven-development]], [[run-benchmark]] | ⚪ Initial |\n\n"

        md += "## 🧪 Agent Skills (Скиллы)\n"
        for s in self.catalog["skills"]:
            md += f"- **[[{s['name']}]]** (file:///{s['path']}): {s['description'][:100]}...\n"
        
        if self.catalog.get("experience"):
            md += "\n## 📜 Recent Experience (Живой Опыт)\n"
            for e in self.catalog["experience"]:
                md += f"- [[{e['name']}]] (file:///{e['path']})\n"

        md += "\n## 🗺️ Agent Harness Docs (Progressive Disclosure)\n"
        for d in self.catalog["docs"]:
            md += f"- [[{d['name']}]] (file:///{d['path']}): {d['title']} — status={d['status']}\n"

        if self.catalog.get("wiki"):
            md += "\n## Wiki-Core Derived Knowledge\n"
            for d in self.catalog["wiki"][:50]:
                md += f"- [[{d['name']}]] (file:///{d['path']}): {d['title']} — status={d['status']}\n"

        md += "\n## ⚖️ Governance & Rules (Правила)\n"
        for r in self.catalog["rules"]:
            md += f"- [[{r['name']}]] (file:///{r['path']})\n"
            
        md += "\n## ⚙️ Workflows (Воркфлоу/Алгоритмы)\n"
        for w in self.catalog["workflows"]:
            md += f"- [[{w['name']}]] (file:///{w['path']}): {w['description']}\n"
            
        md += "\n## 🛠️ System Configs (Конфиги и Тулсы)\n"
        for layer in ("global", "vertical_pack", "tooling"):
            layer_configs = [c for c in self.catalog["configs"] if c.get("layer") == layer]
            if layer_configs:
                md += f"\n### {layer}\n"
                for c in layer_configs:
                    md += f"- {c['name']} (file:///{c['path']})\n"

        validation = self.catalog.get("validation", {})
        md += "\n## ✅ Catalog Validation\n"
        md += f"- Missing paths: {len(validation.get('missing_paths', []))}\n"
        md += f"- Stale docs: {len(validation.get('stale_docs', []))}\n"
            
        md += "\n---\n*Last Cataloged: " + os.popen("date").read().strip() + "*\n"
        with open(output_path, "w", encoding="utf-8") as f:
            f.write(md)
        print(f"Atlas MD saved to {output_path}")

def main(argv=None):
    parser = argparse.ArgumentParser(description="Rebuild Antigravity asset catalog")
    parser.add_argument("--dry-run", action="store_true", help="Scan and print summary without writing catalog or Atlas")
    parser.add_argument("--root", default=".", help="Repository root")
    args = parser.parse_args(argv)

    cataloger = RepoCataloger(args.root)
    current_hash = cataloger.get_current_state_hash()
    
    # Check if catalog exists and has same hash
    catalog_path = cataloger.root / "configs/orchestrator/catalog.json"
    if not args.dry_run and catalog_path.exists():
        try:
            with open(catalog_path, "r") as f:
                old_catalog = json.load(f)
                if old_catalog.get("state_hash") == current_hash:
                    return 0 # No changes
        except Exception: pass

    cataloger.scan_skills()
    cataloger.scan_rules()
    cataloger.scan_workflows()
    cataloger.scan_configs()
    cataloger.scan_docs()
    cataloger.scan_wiki_core()
    cataloger.scan_experience()
    cataloger.validate_paths()
    cataloger.catalog["state_hash"] = current_hash # Store the hash
    if args.dry_run:
        print(json.dumps({
            "status": "ok",
            "counts": {
                "skills": len(cataloger.catalog["skills"]),
                "rules": len(cataloger.catalog["rules"]),
                "workflows": len(cataloger.catalog["workflows"]),
                "configs": len(cataloger.catalog["configs"]),
                "docs": len(cataloger.catalog["docs"]),
                "wiki": len(cataloger.catalog["wiki"]),
                "experience": len(cataloger.catalog.get("experience", [])),
            },
            "validation": cataloger.catalog["validation"],
        }, ensure_ascii=False, indent=2))
        return 0
    cataloger.save_catalog(str(catalog_path))
    cataloger.generate_atlas_md(str(cataloger.root / "docs/ki/ANTIGRAVITY_ATLAS.md"))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
