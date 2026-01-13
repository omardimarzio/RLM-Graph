from dataclasses import dataclass
from typing import Dict, Any, List

@dataclass
class Budget:
    max_steps: int = 10
    max_depth: int = 5
    max_nodes_visited: int = 1000
    timeout_seconds: float = 60.0

class StopReason:
    BUDGET_EXCEEDED = "BUDGET_EXCEEDED"
    INTENT_SATISFIED = "INTENT_SATISFIED"
    NO_PROGRESS = "NO_PROGRESS"
    ERROR = "ERROR"

class StopRulesEngine:
    def __init__(self, budget: Budget):
        self.budget = budget
        self.steps_count = 0
        self.nodes_visited_count = 0
        
    def check_budget(self, current_depth: int) -> str:
        if self.steps_count >= self.budget.max_steps:
            return f"{StopReason.BUDGET_EXCEEDED}: Max steps {self.budget.max_steps}"
        
        if current_depth > self.budget.max_depth:
            return f"{StopReason.BUDGET_EXCEEDED}: Max depth {self.budget.max_depth}"
            
        if self.nodes_visited_count > self.budget.max_nodes_visited:
            return f"{StopReason.BUDGET_EXCEEDED}: Max nodes {self.budget.max_nodes_visited}"
            
        return None

    def increment_metrics(self, new_nodes_count: int = 0):
        self.steps_count += 1
        self.nodes_visited_count += new_nodes_count

    def should_stop(self, current_depth: int, satisfaction_signal: bool = False) -> str:
        if satisfaction_signal:
            return StopReason.INTENT_SATISFIED
            
        return self.check_budget(current_depth)
