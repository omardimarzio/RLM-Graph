import json
import time
from typing import Dict, Any, List
from datetime import datetime

class AuditLogger:
    def __init__(self, log_path: str = "trace_log.jsonl"):
        self.log_path = log_path
        # Clear log on init for MVP
        with open(self.log_path, 'w') as f:
            pass

    def log_event(self, event_type: str, payload: Dict[str, Any]):
        entry = {
            "timestamp": datetime.now().isoformat(),
            "type": event_type,
            "payload": payload
        }
        with open(self.log_path, 'a') as f:
            f.write(json.dumps(entry) + "\n")

    def log_step(self, step_id: int, scope_id: str, action: str, result_summary: str):
        self.log_event("STEP", {
            "step_id": step_id,
            "scope_id": scope_id,
            "action": action,
            "result": result_summary
        })

    def log_decision(self, decision: str, reason: str):
        self.log_event("DECISION", {
            "decision": decision,
            "reason": reason
        })
