import json
import datetime
from pathlib import Path

class TraceLogger:
    def __init__(self, log_dir: Path):
        self.log_dir = log_dir
        self.log_dir.mkdir(parents=True, exist_ok=True)
        
    def log_trace(self, task_id: str, outcome: dict):
        trace_file = self.log_dir / f"trace_{task_id}.json"
        
        trace_data = {
            "timestamp": datetime.datetime.now().isoformat(),
            "task_id": task_id,
            "outcome": outcome
        }
        
        with open(trace_file, 'w') as f:
            json.dump(trace_data, f, indent=2)
            
        print(f"Trace logged to {trace_file}")
