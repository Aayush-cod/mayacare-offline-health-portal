import pytest
from fastapi.testclient import TestClient
from app import config
from app.main import app
from app.rag import llm, reranker
from app.services import documents


@pytest.fixture
def client(tmp_path, monkeypatch):
    """Temporary database and fake models, so tests run without Ollama."""
    monkeypatch.setattr(config, "DB_PATH", tmp_path / "test.db")
    monkeypatch.setattr(config, "CHROMA_DIR", tmp_path / "chroma")
    monkeypatch.setattr(llm, "call", lambda path, body: {
        "embeddings": [[len(t), t.count("a"), 1] for t in body["input"]]})
    monkeypatch.setattr(llm, "generate", lambda *a, **k: "From your documents [1].")
    monkeypatch.setattr(reranker, "score", lambda q, texts: [float(len(t)) for t in texts])
    documents.ingest_folder()
    return TestClient(app)
