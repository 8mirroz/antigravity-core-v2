import os
import re
import json
import argparse
from pathlib import Path
import sys

# Add src to path for internal modules
scripts_dir = Path(__file__).parent
sys.path.append(str(scripts_dir.parent / "repos/packages/agent-os/scripts"))
try:
    from graph_memory_bridge import GraphMemoryBridge
except ImportError:
    # Minimal fallback GraphBridge if needed
    class GraphMemoryBridge:
        def __init__(self, v): self.vault = Path(v)
        def build_graph(self, c=None): pass
        def find_related(self, q, d=1): return {"related_nodes": []}

def extract_wisdom(note_path):
    """Extracts key lessons or descriptions from an Obsidian note."""
    if not note_path.exists(): return ""
    
    with open(note_path, "r", encoding="utf-8") as f:
        content = f.read()
    
    # Strategy 1: Look for specific headers
    wisdom_headers = ["# Lessons Learned", "# Уроки", "# Ретроспектива", "# Опыт"]
    for header in wisdom_headers:
        match = re.search(f"{header}\n(.*?)(?=\n#|$)", content, re.DOTALL | re.IGNORECASE)
        if match:
            return match.group(1).strip()
    
    # Strategy 2: First non-YAML, non-header paragraph
    body = re.sub(r'^---.*?---\s*', '', content, flags=re.DOTALL) # Remove YAML
    body = re.sub(r'#+ .*?\n', '', body) # Remove headers
    paragraphs = [p.strip() for p in body.split("\n\n") if p.strip()]
    if paragraphs:
        return paragraphs[0][:300] + "..." if len(paragraphs[0]) > 300 else paragraphs[0]
        
    return ""

def is_relevant(wisdom: str, topic: str, source: str = "", context: str = "") -> bool:
    """Enhanced semantic validation to prevent Context Pollution."""
    wisdom_lower = (wisdom + " " + source).lower()
    # Normalize topic and context (e.g. "ui-premium" -> ["ui", "premium"])
    topic_clean = topic.lower().replace("-", " ").replace("_", " ")
    context_clean = context.lower()
    
    topic_words = set(topic_clean.split())
    context_words = set(re.findall(r'\w+', context_clean))
    
    if len(wisdom_lower) < 15: return False
    
    # Check for direct mention of the topic slug, normalized title, or context keywords
    if topic.lower() in wisdom_lower or topic_clean in wisdom_lower:
        return True
        
    # Check for meaningful word overlap with topic OR context
    wisdom_words = set(re.findall(r'\w+', wisdom_lower))
    topic_overlap = topic_words.intersection(wisdom_words)
    context_overlap = context_words.intersection(wisdom_words)
    
    # Exclude very common small words from context_overlap? (e.g. "the", "a", "use")
    stop_words = {"the", "a", "an", "is", "are", "use", "using", "with", "for", "to", "in", "on", "at"}
    context_overlap = context_overlap - stop_words
    
    if not topic_overlap and not context_overlap: return False
    
    # Match found
    return True

def get_experience(topic: str, vault: str = '.', limit: int = 3, context: str = ""):
    bridge = GraphMemoryBridge(vault)
    catalog_path = Path("configs/orchestrator/catalog.json")
    bridge.build_graph(str(catalog_path) if catalog_path.exists() else None)
    
    related_nodes = []
    target_dirs = ["brain", "docs", "Zera"]
    
    target_topic = topic.lower()
    for node, links in bridge.graph.items():
        if any(target_topic == str(link).lower() or target_topic in str(link).lower() for link in links):
            related_nodes.append(node)
            
    related_nodes.extend(bridge.find_related(topic, depth=1).get("related_nodes", []))
    related_nodes = list(set(related_nodes))
    
    experiences = []
    for node in related_nodes:
        found_file = None
        for d in target_dirs:
            dir_path = Path(vault) / d
            if not dir_path.exists(): continue
            for root, _, files in os.walk(dir_path):
                if f"{node}.md" in files:
                    found_file = Path(root) / f"{node}.md"
                    break
            if found_file: break
        
        if found_file:
            wisdom = extract_wisdom(found_file)
            if wisdom and is_relevant(wisdom, topic, node, context):
                experiences.append({
                    "source": node,
                    "wisdom": wisdom,
                    "path": str(found_file)
                })
    
    experiences.sort(key=lambda x: Path(x["path"]).stat().st_mtime, reverse=True)
    return experiences[:limit]

def main():
    parser = argparse.ArgumentParser(description='Experience Discovery Engine for Obsidian')
    parser.add_argument('topic', help='Skill or Topic to find experience for')
    parser.add_argument('--vault', default='.', help='Obsidian vault path')
    parser.add_argument('--limit', type=int, default=3, help='Max experiences to return')
    parser.add_argument('--context', default='', help='Additional context for relevance (e.g. description)')
    args = parser.parse_args()
    
    experiences = get_experience(args.topic, args.vault, args.limit, args.context)
    print(json.dumps(experiences, indent=2, ensure_ascii=False))

if __name__ == "__main__":
    main()
