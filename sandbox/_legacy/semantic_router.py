import os
import re
import sys

REGISTRY_PATH = "configs/registry/agents"

def get_agents():
    agents = []
    for root, dirs, files in os.walk(REGISTRY_PATH):
        for f in files:
            if f.endswith(".md"):
                path = os.path.join(root, f)
                with open(path, "r") as file:
                    content = file.read()
                    # Extract description from frontmatter
                    match = re.search(r'description:\s*(.*)', content)
                    desc = match.group(1) if match else ""
                    agents.append({"id": f.replace(".md", ""), "desc": desc, "path": path})
    return agents

def route(query):
    agents = get_agents()
    query_lower = query.lower()
    
    best_match = None
    max_score = -1
    
    for agent in agents:
        # Simple keyword overlap for simulation
        score = sum(1 for word in query_lower.split() if word in agent["desc"].lower())
        if score > max_score:
            max_score = score
            best_match = agent
            
    if best_match:
        return {"agent": best_match, "score": max_score}
    return None

if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Usage: python3 semantic_router.py <query>")
    else:
        result = route(sys.argv[1])
        if result:
            print(f"ROUTED_AGENT: {result['agent']['id']}")
            print(f"REASON: Semantic match (score {result['score']})")
        else:
            print("ROUTED_AGENT: default-engineer")
