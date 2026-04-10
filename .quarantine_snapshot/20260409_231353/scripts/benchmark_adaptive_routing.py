import random
from scripts.tracing_collector import collector
from scripts.adaptive_router import router

def simulate_environment():
    workflows = ["deep_research", "codegen", "estimator_build"]
    regions = ["global_west", "russia_adapted", "privacy_first"]
    
    results = {"success": 0, "failover_prevented_crash": 0, "terminal_crash": 0}
    
    for i in range(100): # 100 epochs
        wf = random.choice(workflows)
        region = random.choice(regions)
        
        # Simulate network weather
        if random.random() < 0.2:
            # Inject rate limit hits organically
            if wf == "estimator_build":
                collector.log_connector_call("pdf_parser", success=False, rate_limited=True)
            elif wf == "codegen":
                collector.log_connector_call("github", success=False, rate_limited=True)
            
        route_decision = router.evaluate_route(wf, region)
        
        if route_decision["fallback"]:
            results["failover_prevented_crash"] += 1
            # Simulation logs that the fallback providers succeeded
            collector.log_workflow_step(wf, "exec", 2000, True) 
        else:
            if route_decision.get("mode") == "degraded_primary":
                # It forced primary despite degradation -> simulates crash
                results["terminal_crash"] += 1
                collector.log_workflow_step(wf, "exec", 15000, False, is_retry=True)
            else:
                results["success"] += 1
                collector.log_workflow_step(wf, "exec", 800, True)

    print("\n=== ADAPTIVE ROUTING METRICS ===")
    print(f"Total Epochs: 100")
    print(f"Clean Successes: {results['success']}")
    print(f"Failovers that saved the task: {results['failover_prevented_crash']}")
    print(f"Terminal Crashes (Due to 'manual' failover logic ignoring metrics): {results['terminal_crash']}")
    
    score = (results['success'] + results['failover_prevented_crash']) / 100.0
    print(f"\nSystem Resilience Score: {score*100}%")

if __name__ == "__main__":
    simulate_environment()
