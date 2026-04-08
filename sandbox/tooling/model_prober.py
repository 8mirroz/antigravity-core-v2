import time
import yaml
import os

MODELS_CONFIG = "configs/orchestrator/models.yaml"
OVERLAY_FILE = ".agent/runtime/model_ovl.yaml"

def probe_models():
    if not os.path.exists(MODELS_CONFIG):
        print(f"[ERROR] {MODELS_CONFIG} not found")
        return

    with open(MODELS_CONFIG, "r") as f:
        config = yaml.safe_load(f)
    
    models = config.get("models", {})
    # We only probe primary roles to save time/tokens
    probes = ["MODEL_ENGINEER_PRIMARY", "MODEL_ARCHITECT_PRIMARY", "MODEL_FAST_PRIMARY"]
    
    overlay = {"version": "1.0-runtime", "metrics": {}, "overrides": {}}
    
    for p in probes:
        model_id = models.get(p)
        if not model_id: continue
        
        print(f"[PROBE] Testing {model_id}...")
        start = time.time()
        # In a real system, we would call the LLM here. 
        # For this implementation, we simulate the logic.
        success = True # Simulated
        latency = 0.5 # Simulated 500ms
        
        overlay["metrics"][p] = {
            "latency": latency,
            "last_check": time.time(),
            "status": "online" if success else "offline"
        }
        
        # Logic: If latency > 5s or status offline, trigger override
        if latency > 5 or not success:
            fallback = models.get(f"{p.replace('_PRIMARY', '_STABILITY')}")
            if fallback:
                overlay["overrides"][p] = fallback
                print(f"[ALERT] High latency/Offline! Overriding {p} -> {fallback}")

    with open(OVERLAY_FILE, "w") as f:
        yaml.dump(overlay, f)
    print(f"[OK] Dynamic Overlay updated at {OVERLAY_FILE}")

if __name__ == "__main__":
    probe_models()
