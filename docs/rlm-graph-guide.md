# RLM-Graph Guide

RLM-Graph enhances the Recursive Language Model (RLM) framework by adding a structured Knowledge Graph as an execution environment. This guide explains the core concepts and how to use them.

## Core Concepts

### 1. Graphification
The process of converting unstructured text into a Knowledge Graph.
- **Docs**: The top-level containers.
- **Sections**: Logical divisions within a document.
- **Chunks**: Small snippets of text (approx. 500 characters) for grounding.
- **Entities**: Extracted subjects (e.g., people, projects, technologies) linked to chunks.

### 2. Hybrid Search
The agent uses two types of search:
- **Semantic Search**: Find chunks based on meaning using vector embeddings.
- **Topological Navigation**: Explore related nodes via graph edges (e.g., finding the neighbors of a chunk or section).

### 3. Recursive Scope
When the agent needs to deep-dive into a specific sub-problem, it can use the `recurse` tool. This spawns a new RLM instance limited to a specific "scope" (a subset of graph nodes), preventing context overflow and ensuring focus.

## Tooling Contract

The agent has access to the following tools:

- `node_find(label, properties)`: Locate nodes by type and attributes.
- `neighbors(node_id)`: Find connected entities or related chunks.
- `semantic_search(query)`: Find the most relevant chunks using vector similarity.
- `recurse(node_ids, query)`: Delegate a sub-task to a fresh scoped agent.
- `answer(text)`: Provide the final answer once the intent is satisfied.

## Best Practices

- **Initialize Memory**: Always start by exploring the graph to populate the internal `<memory>` block.
- **Cite Evidence**: Use the `id` of chunks or entities in your final response to ensure auditability.
- **Budget Awareness**: Keep an eye on iterations. Use `semantic_search` to find high-value entry points quickly.

## Configuration

All paths and model settings are centralized in `rlm_graph/config.py`. You can override these via environment variables:

- `RLM_DB_PATH`: Path to the Kùzu database.
- `OPENAI_API_KEY`: Required for the LLM backend.
- `RLM_EMBEDDING_MODEL`: The sentence-transformer model to use.
