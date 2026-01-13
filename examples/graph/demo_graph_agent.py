import os
import sys
from rlm.core.rlm import RLM
from rlm_graph.config import DEFAULT_BACKEND, DEFAULT_MODEL, DEFAULT_MAX_ITERATIONS

# Ensure we are in project root and can import modules
sys.path.append(os.getcwd())

# Configuration
BACKEND = DEFAULT_BACKEND
MODEL = DEFAULT_MODEL
MAX_ITERATIONS = DEFAULT_MAX_ITERATIONS

# System Prompt
SYSTEM_PROMPT_PATH = "rlm_graph/prompts/system_prompt.md"
with open(SYSTEM_PROMPT_PATH, 'r') as f:
    SYSTEM_PROMPT = f.read()

def build_tagged_context(query: str) -> str:
    """
    Build the context with explicit XML tags to anchor the query and memory.
    """
    return f"""<query>
{query}
</query>

<memory>
Empty - start by exploring the graph to find relevant nodes.
</memory>

<graph_context>
Use the tools above to explore the graph and find information relevant to the query.
Start by searching for documents or entities related to the key terms in the query.
</graph_context>
"""

def main():
    print("=== RLM-Graph Agent Demo (Real LLM) ===")
    
    if not os.getenv("OPENAI_API_KEY"):
        print("Error: OPENAI_API_KEY not set.")
        return

    # The user's query
    user_query = "How do I get started with RLM? Find the relevant document and summarize the steps."
    
    # Build tagged context
    tagged_context = build_tagged_context(user_query)
    
    print(f"Query: {user_query}")
    print("Initializing RLM Agent...")
    
    # Inject tools via setup_code
    setup_code = """
from rlm_graph.tools import node_find, node_get, neighbors, subgraph, answer, recurse, semantic_search
print("Graph Tools Loaded (including semantic_search).")
"""

    rlm = RLM(
        backend=BACKEND,
        backend_kwargs={"model_name": MODEL},
        environment="local",
        environment_kwargs={"setup_code": setup_code},
        custom_system_prompt=SYSTEM_PROMPT,
        verbose=True,
        max_iterations=MAX_ITERATIONS
    )
    
    # Pass the tagged context, and optionally the query as root_prompt for extra grounding
    result = rlm.completion(tagged_context, root_prompt=user_query)
    
    print("\n=== Final Result ===")
    print(result.response)

if __name__ == "__main__":
    main()
