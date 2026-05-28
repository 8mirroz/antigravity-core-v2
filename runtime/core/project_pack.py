import yaml
from pathlib import Path
from dataclasses import dataclass, field
from typing import List, Dict

@dataclass
class ProjectPack:
    id: str
    name: str
    version: str
    domain: str
    agents: List[str] = field(default_factory=list)
    workflows: List[str] = field(default_factory=list)
    quality_gates: List[str] = field(default_factory=list)
    memory_policy: Dict = field(default_factory=dict)
    output_templates: List[str] = field(default_factory=list)

def load_project_pack(base_dir: Path, pack_type: str) -> ProjectPack:
    pack_dir = base_dir / "project-packs" / pack_type
    
    if not pack_dir.exists():
        raise FileNotFoundError(f"Project pack {pack_type} not found at {pack_dir}")
        
    with open(pack_dir / "pack.yaml", 'r') as f:
        data = yaml.safe_load(f)
        
    if not data:
        raise ValueError("Invalid pack.yaml")
        
    # Read output templates if they exist
    output_templates = []
    templates_dir = pack_dir / "output_templates"
    if templates_dir.exists():
        output_templates = [f.name for f in templates_dir.glob("*.md")]
        
    return ProjectPack(
        id=pack_type,
        name=data.get("project_type", pack_type),
        version=data.get("version", "1.0.0"),
        domain=data.get("domain", "unknown"),
        agents=data.get("agents", []),
        workflows=data.get("workflows", []),
        quality_gates=data.get("quality_gates", []),
        memory_policy={}, # would load from memory_policy.yaml
        output_templates=output_templates
    )
