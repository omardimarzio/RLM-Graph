from typing import List, Dict, Any
from .scope_manager import ScopeManager, Scope
from rlm_graph.graph_env.adapters.base import GraphAdapter

class NarrowingOperators:
    """
    Operators to reduce or manipulate scopes.
    """
    def __init__(self, manager: ScopeManager):
        self.manager = manager
        self.adapter = manager.adapter

    def by_type(self, scope_id: str, label: str) -> Scope:
        """Filter scope to only nodes of a certain label."""
        scope = self.manager.scope_get(scope_id)
        if not scope: pass # raise
        
        # We need to check types. Adapter.node_get returns dict with label? 
        # KuzuAdapter returns dict with props. 
        # Kuzu query: MATCH (n:Label) WHERE n.id IN [...]
        # This is more efficient than fetching all.
        
        # But wait, Kuzu adapter doesn't expose generic "check Type for list" easily.
        # We can do: MATCH (n:Type) WHERE n.id IN $ids RETURN n.id
        
        # We need to chunk the ids if too large.
        ids_list = list(scope.node_ids)
        filtered_ids = []
        
        # Simple loop approach if list is small. 
        # Optimized: Adapter find with ID filter.
        
        # Let's add a helper in adapter or do loop.
        # Efficient way:
        # result = adapter.execute_query(f"MATCH (n:{label}) WHERE n.id IN $ids RETURN n.id", ids)
        # But we need batching.
        
        # For MVP, let's fetch node and check (slow but safe).
        # Actually, my KuzuAdapter node_get doesn't return Label in the dict unless I ask for it or include it.
        # My node_get does "MATCH (n:T) ... RETURN n". The 'n' object usually has label info in recent Kuzu?
        # In my debug output: `'_label': 'Doc'` was present in the Kuzu result dict! 
        # See Step 76: result content had `'_label': 'Doc'`.
        
        for nid in ids_list:
            node_data = self.adapter.node_get(nid) # This is expensive loop.
            if node_data and node_data.get('_label') == label:
                filtered_ids.append(nid)
                
        return self.manager.scope_create(filtered_ids, f"Narrowed {scope_id} by type {label}")

    def by_neighbors(self, scope_id: str, rel_type: str = None, direction: str = "BOTH") -> Scope:
        """
        Expand scope to neighbors? 
        Or is this narrowing? 
        Actually 'narrowing' usually means subset.
        But 'Graph Recurse' often means "Go to neighbors of current scope".
        If we view RLM as "step to next related nodes", it's an expansion from current nodes, creating a NEW scope.
        
        Let's call it `step_neighbors`.
        """
        scope = self.manager.scope_get(scope_id)
        new_ids = set()
        
        for nid in scope.node_ids:
            # Batching missing again.
            nbrs = self.adapter.neighbors(nid, rel_type, direction)
            for n in nbrs:
                # n is dict of neighbor
                node_id = n.get('id')
                if node_id:
                    new_ids.add(node_id)
                    
        return self.manager.scope_create(list(new_ids), f"Neighbors of {scope_id}")
