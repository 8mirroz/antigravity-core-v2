import json
import time
import yaml
from collections import defaultdict
import os

CONFIG_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), '../configs/global'))


def _load_yaml(filepath):
    """Load a YAML file safely. Extracted from CONFupdate_phase2 (2026-04-09)."""
    with open(filepath, 'r') as f:
        return yaml.safe_load(f)

class TracingCollector:
    def __init__(self):
        self.metrics = defaultdict(lambda: {"success": 0, "failures": 0, "retry_count": 0, "avg_latency_ms": 0.0})
        self.connector_health = defaultdict(lambda: {"rate_limit_hits": 0, "successes": 0, "status": "healthy"})
        
        # Load observability thresholds
        obs_path = os.path.join(CONFIG_DIR, 'observability.yaml')
        if os.path.exists(obs_path):
            self.obs_config = _load_yaml(obs_path)
            self.slo = self.obs_config.get("slo_linkage", {})
            self.thresholds = self.obs_config.get("alerting_thresholds", {})
        else:
            self.slo = {}
            self.thresholds = {}

    def log_workflow_step(self, workflow_name, step_name, duration_ms, success, is_retry=False):
        wf = self.metrics[workflow_name]
        if success:
            wf["success"] += 1
        else:
            wf["failures"] += 1
            
        if is_retry:
            wf["retry_count"] += 1
            
        # Moving average
        total_calls = wf["success"] + wf["failures"]
        wf["avg_latency_ms"] = ((wf["avg_latency_ms"] * (total_calls - 1)) + duration_ms) / total_calls

        self._check_workflow_alerts(workflow_name)

    def log_connector_call(self, connector_name, success, rate_limited=False):
        conn = self.connector_health[connector_name]
        if rate_limited:
            conn["rate_limit_hits"] += 1
            
        if success:
            conn["successes"] += 1
            if conn["rate_limit_hits"] > 0:
                conn["rate_limit_hits"] -= 1 # Decay
                
        # Degradation Intelligence
        if conn["rate_limit_hits"] > 3:
            conn["status"] = "degraded"
        if conn["rate_limit_hits"] > 10:
            conn["status"] = "offline"

    def _check_workflow_alerts(self, workflow_name):
        wf = self.metrics[workflow_name]
        
        # Latency SLO check
        limit_ms = int(str(self.slo.get("latency_slo", "10000ms")).replace("ms", ""))
        if wf["avg_latency_ms"] > limit_ms:
            print(f"[ALERT] Workflow {workflow_name} violating latency SLO: {wf['avg_latency_ms']:.2f}ms > {limit_ms}ms")
            
        # Retry count threshold check
        warn_limit = int(str(self.thresholds.get("retry_count", {}).get("warning", "0")).split(" ")[-1]) if not "0" else 2
        if wf["retry_count"] > warn_limit:
            print(f"[WARNING] Workflow {workflow_name} retry frequency ({wf['retry_count']}) approaching unstable boundaries.")

    def get_connector_trust_score(self, connector_name):
        conn = self.connector_health[connector_name]
        if conn["status"] == "offline":
            return 0.0
        elif conn["status"] == "degraded":
            return 0.5
        return 1.0

# Singleton instance
collector = TracingCollector()
