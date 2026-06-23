from pathlib import Path
from dotenv import load_dotenv
import os

load_dotenv()

BASE_DIR = Path(__file__).resolve().parents[3]

STORAGE_DIR = BASE_DIR / "storage"
RAW_PATH = STORAGE_DIR / "raw"

OLLAMA_EMBED_MODEL = os.getenv("OLLAMA_EMBED_MODEL", "nomic-embed-text")
OLLAMA_LLM_MODEL = os.getenv("OLLAMA_LLM_MODEL", "mistral-medium-2508")

TOP_K = int(os.getenv("TOP_K", 20))
CHUNK_SIZE = int(os.getenv("CHUNK_SIZE", 1000))
CHUNK_OVERLAP = int(os.getenv("CHUNK_OVERLAP", 200))

STORAGE_DIR.mkdir(exist_ok=True)
