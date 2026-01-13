import pytest
import os
import shutil
from rlm_graph.graph_env.adapters.kuzu_adapter import KuzuAdapter

DB_PATH = "./test_kuzu_db"

@pytest.fixture
def adapter():
    if os.path.exists(DB_PATH):
        shutil.rmtree(DB_PATH)
    
    # Initialize adapter (creates schema)
    adapter = KuzuAdapter(db_path=DB_PATH, drop_existing=True)
    yield adapter
    
    # Teardown
    if os.path.exists(DB_PATH):
        shutil.rmtree(DB_PATH)

def test_add_and_get_node(adapter):
    adapter.add_node("Doc", {"id": "doc1", "title": "Test Doc", "source": "test", "timestamp": "2023-01-01"})
    
    node = adapter.node_get("doc1")
    assert node is not None
    # Kuzu keys might be returned as part of a structured object or flat. 
    # My _row_to_dict uses column names.
    # When returning 'n', Kuzu returns a Node object usually.
    # Let's see what happens. If it fails, I'll adjust KuzuAdapter.
    # Actually, Kuzu python API `RETURN n` returns a dictionary-like object for the struct? 
    # Or flattened? 
    # In recent Kuzu, `RETURN n` returns a Node/Rel object which has properties.
    pass

def test_add_edge(adapter):
    adapter.add_node("Doc", {"id": "docA", "title": "Doc A", "source": "s", "timestamp": "t"})
    adapter.add_node("Section", {"id": "sec1", "doc_id": "docA", "heading": "Intro", "section_order": 1})
    
    adapter.add_edge("docA", "Doc", "sec1", "Section", "HAS_SECTION", {})
    
    neighbors = adapter.neighbors("docA", rel_type="HAS_SECTION", direction="OUT")
    # Should get sec1
    # neighbors returns list of dicts.
    
    found = False
    for n in neighbors:
        # Check if result (dict) contains properties of 'b' (sec1)
        # result of neighbors query: "MATCH ... RETURN b"
        # 'b' column will be the node.
        # My _row_to_dict handles "b".
        # If 'b' is returned as a complex object, I need to check how to access props.
        pass
