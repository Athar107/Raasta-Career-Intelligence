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
        from streamlit.errors import StreamlitSecretNotFoundError
    except ImportError:
        return default

    try:
        value = st.secrets.get(name)
    except StreamlitSecretNotFoundError:
        return default
    if value:
        return str(value).strip()
    return default


# API
GROQ_API_KEY = _get_secret("GROQ_API_KEY")


def get_groq_client():
    if not GROQ_API_KEY:
        raise RuntimeError(
            "GROQ_API_KEY is not configured. Set it in the local .env file or "
            "in Streamlit Cloud under App settings > Secrets."
        )

    from groq import Groq

    return Groq(api_key=GROQ_API_KEY)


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