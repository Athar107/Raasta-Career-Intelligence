import os
from dotenv import load_dotenv

load_dotenv()


def _get_secret(name, default=None):
    """Pehle environment/.env, phir Streamlit Secrets."""
    value = os.getenv(name)
    if value:
        return value.strip()
    try:
        import streamlit as st
        value = st.secrets.get(name)
        if value:
            return str(value).strip()
    except Exception:
        pass
    return default


# API
GROQ_API_KEY = _get_secret("GROQ_API_KEY")
LLM_MODEL = "openai/gpt-oss-20b"
MAX_TOKENS = 1024

# Data files
JOBS_PATH = "data/raw/jobs.json"
INTERVIEWS_PATH = "data/raw/interviews.json"

# Chunking
CHUNK_SIZE = 800
CHUNK_OVERLAP = 100

# Embeddings
EMBEDDING_MODEL = "all-MiniLM-L6-v2"

# Vector DB
VECTORDB_PATH = "./vectordb"
COLLECTION_NAME = "cs_career_assistant"

# Retrieval
TOP_K_RESULTS = 5

# Job quality filters
MAX_JOB_AGE_DAYS = 30
ALLOW_UNVERIFIED_LINKS = True