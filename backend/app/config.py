import os
from datetime import date
from pathlib import Path

os.environ.setdefault("HF_HUB_OFFLINE", "1")
ROOT = Path(__file__).resolve().parent.parent
DOCS_DIR = ROOT / "data" / "documents"
DB_PATH = ROOT / "data" / "mayacare.db"
CHROMA_DIR = ROOT / "data" / "chroma"
SEED_PATH = ROOT / "data" / "seed_medicines.json"
TODAY = date(2026, 12, 28)  # set by the brief
OLLAMA_URL = os.getenv("OLLAMA_URL", "http://127.0.0.1:11434")
LLM_MODEL = os.getenv("LLM_MODEL", "qwen3.5:4b")
EMBED_MODEL = os.getenv("EMBED_MODEL", "nomic-embed-text")
ASR_BASE = os.getenv("ASR_BASE", "kkarhm/whisper-nep-eng-codemixed-small")
ASR_ADAPTER = os.getenv("ASR_ADAPTER", str(ROOT / "nepglish_lora_adapter_v2"))
RERANK_MODEL = os.getenv("RERANK_MODEL", "cross-encoder/ms-marco-MiniLM-L6-v2")