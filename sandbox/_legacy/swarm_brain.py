import subprocess
import json

def swarm_init(query):
    print("=== SWARM BRAIN INITIALIZING ===")
    
    # 1. Probe models
    print("[1/3] Probing models...")
    subprocess.run(["python3", "sandbox/tooling/model_prober.py"])
    
    # 2. Semantic Discovery
    print("[2/3] Discovering agent...")
    proc = subprocess.run(["python3", "sandbox/tooling/semantic_router.py", query], capture_output=True, text=True)
    agent_id = "default-engineer"
    for line in proc.stdout.splitlines():
        if "ROUTED_AGENT:" in line:
            agent_id = line.split(":")[1].strip()
    print(f"Detected Agent: {agent_id}")
    
    # 3. DNA Injection
    print("[3/3] Injecting DNA...")
    keywords = query.split()
    proc = subprocess.run(["python3", "sandbox/tooling/dna_injector.py", agent_id] + keywords, capture_output=True, text=True)
    dna = proc.stdout.strip()
    
    print("\n=== FINAL AGENT CONTEXT (Genius Edition) ===")
    print(f"Role: {agent_id}")
    print(f"DNA: {dna if dna else 'No project-specific DNA found.'}")
    print("Status: READY FOR EXECUTION")
    
    # 4. Simulation of Execution & Wiki Writeback
    print("\n=== SWARM EXECUTION SIMULATION ===")
    print("[4/4] Executing specific skill & Self-Learning Retro (Writeback)...")
    simulated_outcome = f"Implemented '{query}' successfully. Architecture aligned with Core."
    
    # Dynamic-handoff skill specifies target: wiki/_logs in its knowledge_capture policy
    skill_used = "dynamic-handoff"
    
    proc_write = subprocess.run(
        ["python3", "sandbox/tooling/wiki_writeback.py", skill_used, simulated_outcome, agent_id] + keywords,
        capture_output=True, text=True
    )
    print(proc_write.stdout.strip())
    print("\n=== SWARM RUN COMPLETE ===")

if __name__ == "__main__":
    swarm_init("Implement a secure payment API using hexagonal architecture")
