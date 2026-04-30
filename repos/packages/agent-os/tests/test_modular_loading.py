import os
from pathlib import Path
from agent_os.config_loader import ModularConfigLoader
from agent_os.routing_vector import RoutingVector, RoutingVectorClassifier

def get_repo_root():
    p = Path(__file__).resolve()
    for parent in p.parents:
        if (parent / "Makefile").exists() and (parent / "repos").exists():
            return parent
    return Path.cwd()

def test_config_loader():
    repo_root = get_repo_root()
    print(f"DEBUG: repo_root={repo_root}")
    print(f"DEBUG: cwd={os.getcwd()}")
    loader = ModularConfigLoader(str(repo_root))
    
    path = "configs/global/routing_policy.yaml"
    full_path = os.path.join(str(repo_root), path)
    print(f"DEBUG: full_path={full_path}")
    print(f"DEBUG: exists={os.path.exists(full_path)}")

    suite = loader.load_suite(path)
    print(f"DEBUG: suite type={type(suite)}")
    print(f"DEBUG: suite keys={list(suite.keys()) if isinstance(suite, dict) else 'N/A'}")
    print(f"DEBUG: suite content={suite}")

    assert "components" in suite
    intent_catalog = ModularConfigLoader.get_component(suite, "intent_catalog")
    assert intent_catalog is not None
    assert "intent_profiles" in intent_catalog._data
    print("✓ Successfully resolved intent_catalog component.")

def test_routing_intent_classification():
    repo_root = get_repo_root()
    loader = ModularConfigLoader(repo_root)
    
    print("Testing RoutingVector.from_intent for 'refactor'...")
    vec = RoutingVector.from_intent(repo_root, "refactor")
    
    assert vec.blast_radius == 0.7
    assert vec.novelty == 0.3
    assert vec.ambiguity == 0.4
    print(f"✓ Correct dimensions for 'refactor': {vec}")

def test_classifier_initialization():
    repo_root = get_repo_root()
    classifier = RoutingVectorClassifier(repo_root)
    
    print("Testing classifier initialization and loader access...")
    assert classifier.loader is not None
    print("✓ Classifier initialized with ModularConfigLoader.")

if __name__ == "__main__":
    try:
        test_config_loader()
        test_routing_intent_classification()
        test_classifier_initialization()
        print("\nALL SMOKE TESTS PASSED.")
    except Exception as e:
        print(f"\nTEST FAILED: {e}")
        import traceback
        traceback.print_exc()
