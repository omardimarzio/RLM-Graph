import os

# Project Root
PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

# Database Configuration
DB_PATH = os.path.join(PROJECT_ROOT, "rlm_graph_db")

# Vector Store Configuration
EMBEDDING_MODEL_NAME = "all-MiniLM-L6-v2"
EMBEDDINGS_CACHE_PATH = os.path.join(PROJECT_ROOT, "embeddings_cache.npz")

# RLM Configuration
DEFAULT_MAX_ITERATIONS = 10
DEFAULT_BACKEND = "openai"
DEFAULT_MODEL = "gpt-4o"

# Logging
AUDIT_LOG_PATH = os.path.join(PROJECT_ROOT, "rlm_audit.jsonl")

def get_db_path():
    return os.environ.get("RLM_DB_PATH", DB_PATH)

def get_embedding_model():
    return os.environ.get("RLM_EMBEDDING_MODEL", EMBEDDING_MODEL_NAME)

def get_embeddings_cache_path():
    return os.environ.get("RLM_EMBEDDINGS_CACHE_PATH", EMBEDDINGS_CACHE_PATH)
