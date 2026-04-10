import sys
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
sys.path.append(str(ROOT / "repos/packages/agent-os/src"))

from agent_os.intelligence.prober import ModelProber
from agent_os.intelligence.router import SemanticRouter
from agent_os.intelligence.dna import DNAInjector
from agent_os.intelligence.memory import ExperienceBuffer

def test_intel():
    print("✅ Testing v4.0 Intelligence Modules...")
    
    # 1. Prober
    try:
        prober = ModelProber(repo_root=".")
        print(f"  - Prober config path: {prober.config_path} OK")
    except Exception as e:
        print(f"  - Prober FAILED: {e}")
        return False

    # 2. Router (Hybrid)
    try:
        router = SemanticRouter()
        print(f"  - Router initialized OK")
        res = router.route("Hello world")
        if res:
            print(f"  - Router discovery: {res['agent_id']} OK")
        else:
            print(f"  - Router discovery: None (Expected for generic) OK")
    except Exception as e:
        print(f"  - Router FAILED: {e}")
        return False

    # 3. DNA
    try:
        injector = DNAInjector()
        print(f"  - DNAInjector initialized OK")
    except Exception as e:
        print(f"  - DNA FAILED: {e}")
        return False

    # 4. Memory
    try:
        buffer = ExperienceBuffer()
        print(f"  - ExperienceBuffer initialized OK")
    except Exception as e:
        print(f"  - Memory FAILED: {e}")
        return False

    print("\n🎉 All v4.0 Intelligence modules verified.")
    return True

if __name__ == "__main__":
    if not test_intel():
        sys.exit(1)
