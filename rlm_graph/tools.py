import os
from typing import List, Dict, Any, Optional
from rlm_graph.graph_env.adapters.kuzu_adapter import KuzuAdapter
from rlm_graph.scope.scope_manager import ScopeManager, Scope
from rlm.core.rlm import RLM  # For recursion

from rlm_graph.config import get_db_path

_DB_PATH = get_db_path()

# Lazy initialization to prevent DB recreation on import
_ADAPTER = None
_SCOPE_MANAGER = None
_VECTOR_STORE = None

def _get_adapter():
    global _ADAPTER
    if _ADAPTER is None:
        _ADAPTER = KuzuAdapter(_DB_PATH)  # drop_existing=False by default
    return _ADAPTER

def _get_scope_manager():
    global _SCOPE_MANAGER
    if _SCOPE_MANAGER is None:
        _SCOPE_MANAGER = ScopeManager(_get_adapter())
    return _SCOPE_MANAGER

def _get_vector_store():
    global _VECTOR_STORE
    if _VECTOR_STORE is None:
        from rlm_graph.graph_env.vector_store import VectorStore
        _VECTOR_STORE = VectorStore(_get_adapter())
    return _VECTOR_STORE

import json

def _print_result(res: Any):
    """Helper to print result for REPL capture."""
    try:
        print(json.dumps(res, indent=2, default=str))
    except Exception:
        print(str(res))

def semantic_search(query: str, top_k: int = 5) -> List[Dict[str, Any]]:
    """
    Search for chunks semantically similar to the query.
    Uses vector embeddings for similarity matching.
    """
    print(f"[TOOL] semantic_search(query='{query[:50]}...', top_k={top_k})")
    vs = _get_vector_store()
    res = vs.search(query, top_k)
    # Simplify output for readability
    simplified = []
    for r in res:
        simplified.append({
            "id": r.get("id"),
            "text": r.get("text", "")[:200] + "..." if len(r.get("text", "")) > 200 else r.get("text", ""),
            "section_id": r.get("section_id"),
            "score": round(r.get("similarity_score", 0), 3)
        })
    _print_result(simplified)
    return res

def node_find(label: str = None, properties: dict = None, limit: int = 10) -> List[Dict[str, Any]]:
    """Find nodes in the graph."""
    print(f"[TOOL] node_find(label={label}, properties={properties})")
    res = _get_adapter().node_find(label, properties, limit)
    _print_result(res)
    return res

def node_get(node_id: str) -> Optional[Dict[str, Any]]:
    """Get details of a node."""
    print(f"[TOOL] node_get({node_id})")
    res = _get_adapter().node_get(node_id)
    _print_result(res)
    return res

def neighbors(node_id: str, rel_type: str = None, direction: str = "BOTH", limit: int = 50) -> List[Dict[str, Any]]:
    """Get neighbors of a node."""
    print(f"[TOOL] neighbors({node_id}, {rel_type}, {direction})")
    res = _get_adapter().neighbors(node_id, rel_type, direction, limit)
    _print_result(res)
    return res

def subgraph(seed_ids: List[str], k_hops: int = 1) -> Dict[str, Any]:
    """Get a subgraph around seed nodes."""
    print(f"[TOOL] subgraph({seed_ids}, k={k_hops})")
    res = _get_adapter().subgraph(seed_ids, k_hops)
    _print_result(res)
    return res

def answer(text: str, evidence: List[str]):
    """Final answer."""
    print(f"[TOOL] answer: {text} (evidence: {len(evidence)})")
    # In RLM, we usually return the string as the final result of the execution block
    # so the model sees it.
    # Or strict contract: returning a special object that signals STOP.
    return f"FINAL ANSWER: {text}\nEVIDENCE: {evidence}"

def recurse(query: str, node_ids: List[str]) -> str:
    """
    Recursively call the agent on a specific set of nodes (scope).
    This creates a new RLM instance focused ONLY on the provided nodes.
    """
    print(f"[TOOL] recurse(query='{query}', nodes={len(node_ids)})")
    
    # Create a scope
    scope = _get_scope_manager().scope_create(node_ids, description=f"Recursion for: {query}")
    
    # Retrieve content for these nodes to form the context
    # For MVP, we just dump the node text.
    nodes_data = _get_scope_manager().scope_nodes(scope.id)
    
    # Construct context string
    context_str = f"Context Scoped to {len(nodes_data)} nodes:\n"
    for n in nodes_data:
        # Try to get text or relevant fields
        content = n.get('text') or n.get('description') or str(n)
        context_str += f"-- Node {n.get('id')} ({n.get('_label', 'Node')}) --\n{content}\n\n"
        
    # Instantiate new RLM
    # We reuse env vars for backend.
    # Note: Recursive depth limit should be handled.
    backend = os.getenv("RLM_BACKEND", "openai")
    model = os.getenv("RLM_MODEL", "gpt-4o")
    
    # We strictly use local env for recursion to avoid overhead, 
    # but we need to ensure tools are available there too!
    # Recursive RLM will import tools again -> _ADAPTER singleton reused.
    
    with RLM(
        backend=backend,
        backend_kwargs={"model_name": model},
        environment="local",
        environment_kwargs={
            "setup_code": "from rlm_graph.tools import *"
        }
    ) as sub_rlm:
        res = sub_rlm.completion(context_str, root_prompt=query)
        return f"Recursion Result: {res.response}"
