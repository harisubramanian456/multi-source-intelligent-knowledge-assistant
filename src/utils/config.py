
import os
from pathlib import Path

from dotenv import load_dotenv


# Load environment variables
BASE_DIR = Path(__file__).resolve().parents[2]

load_dotenv(BASE_DIR / ".env")


# Project directories
DATA_DIR = BASE_DIR / "data"
DOCUMENTS_DIR = DATA_DIR / "documents"
PROCESSED_DIR = DATA_DIR / "processed"


# API configuration
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")
GEMINI_MODEL = os.getenv(
    "GEMINI_MODEL",
    "gemini-2.5-flash"
)


# Embedding configuration
EMBEDDING_MODEL = os.getenv(
    "EMBEDDING_MODEL",
    "sentence-transformers/all-MiniLM-L6-v2"
)


# Vector database configuration
CHROMA_DB_PATH = BASE_DIR / os.getenv(
    "CHROMA_DB_PATH",
    "data/chroma_db"
)

COLLECTION_NAME = os.getenv(
    "COLLECTION_NAME",
    "knowledge_assistant"
)


# Retrieval configuration
RETRIEVAL_TOP_K = int(
    os.getenv("RETRIEVAL_TOP_K", "10")
)

RERANK_TOP_K = int(
    os.getenv("RERANK_TOP_K", "4")
)


# Create required directories
DOCUMENTS_DIR.mkdir(parents=True, exist_ok=True)
PROCESSED_DIR.mkdir(parents=True, exist_ok=True)
CHROMA_DB_PATH.mkdir(parents=True, exist_ok=True)
