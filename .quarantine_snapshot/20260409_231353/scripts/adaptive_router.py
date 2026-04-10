import os
import yaml
from scripts.tracing_collector import collector

CONFIG_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), '../configs/global'))


def _load_yaml(filepath):
    """Load a YAML file safely. Extracted from CONFupdate_phase2 (2026-04-09)."""
    with open(filepath, 'r') as f:
        return yaml.safe_load(f)

class AdaptiveRouter:
    def __init__(self):
        self.platform_config = _load_yaml(os.path.join(CONFIG_DIR, 'platform_mode.yaml'))
        self.region_config = _load_yaml(os.path.join(CONFIG_DIR, 'region_profiles.yaml'))
        self.workflows = _load_yaml(os.path.join(CONFIG_DIR, 'workflow_graphs.yaml'))
        self.connectors = _load_yaml(os.path.join(CONFIG_DIR, 'connectors_registry.yaml'))
        
    def evaluate_route(self, workflow_name, region_profile_name):
        print(f"Evaluating route for {workflow_name} in {region_profile_name}...")
        
        workflow = self.workflows.get("workflows", {}).get(workflow_name)
        if not workflow:
            return {"fallback": True, "reason": "Workflow undefined"}
            
        # Connector Trust Check (Memory-Aware Policy Routing)
        required_tools = workflow.get("tools", [])
        degraded_tools = []
        for tool in required_tools:
            if tool in self.connectors.get("connectors", {}):
                score = collector.get_connector_trust_score(tool)
                if score < 1.0:
                    degraded_tools.append(tool)
                    
        region = self.region_config.get("profiles", {}).get(region_profile_name, {})
        failover_logic = region.get("failover_logic", "manual")
        
        # Tie-Break Rules Execution
        if not degraded_tools:
            return {"fallback": False, "mode": "primary", "providers": region.get("preferred_providers", [])}
            
        print(f"  [!] Degraded tools detected: {degraded_tools}")
        
        if failover_logic in ["auto", "aggressive_auto"]:
            # Policy-driven arbitration: Route directly to fallback stack if primary path is compromised
            return {
                "fallback": True, 
                "mode": self.platform_config.get("modes", {}).get("hybrid", {}).get("fallback_mode_on_failure", "pro"),
                "providers": region.get("fallback_stack", []),
                "reason": "Automated failover triggered by tracing thresholds."
            }
        else:
            # Manual degradation -> return primary but alert
            return {
                "fallback": False, 
                "mode": "degraded_primary", 
                "providers": region.get("preferred_providers", []),
                "reason": "Manual failover logic ignores degradation alerts."
            }

router = AdaptiveRouter()
