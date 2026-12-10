import os
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
DB_PATH = BASE_DIR / "agenticrange.db"
FRONTEND_DIST = BASE_DIR / "frontend" / "dist"

OLLAMA_BASE_URL = os.getenv("OLLAMA_URL", "http://127.0.0.1:11434")
DEFAULT_MODEL = os.getenv("AGENTICRANGE_MODEL", "qwen3.5:4b")
AVAILABLE_MODELS = ["qwen3.5:4b", "qwen3.5:2b"]

# CPU-friendly, deterministic Ollama inference options
OLLAMA_OPTIONS = {
    "temperature": 0.0,
    "seed": 42,
    "num_ctx": 4096,
    "num_predict": 1024,
}
OLLAMA_KEEP_ALIVE = "30m"
OLLAMA_TIMEOUT = 120.0
MAX_AGENT_STEPS = 6
