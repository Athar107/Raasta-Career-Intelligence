import os
from pathlib import Path

from dotenv import load_dotenv

PROJECT_ROOT = Path(__file__).resolve().parent
load_dotenv(PROJECT_ROOT / ".env")

# API
GROQ_API_KEY = os.getenv("GROQ_API_KEY", "").strip()
LLM_MODEL = "openai/gpt-oss-20b"
MAX_TOKENS = 1024


def get_groq_client():
    if not GROQ_API_KEY or GROQ_API_KEY == "your_groq_api_key_here":
        raise RuntimeError(
            "A valid GROQ_API_KEY is not configured. Add your Groq API key to "
            "the project .env file; see .env.example for the format."
        )
    from groq import Groq

    return Groq(api_key=GROQ_API_KEY)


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
MAX_JOB_AGE_DAYS = 14            # isse purani jobs nahi dikhengi
ALLOW_UNVERIFIED_LINKS = True    # False = sirf wahi links jo verify ho gaye