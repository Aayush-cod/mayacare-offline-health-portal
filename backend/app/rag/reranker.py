from functools import lru_cache

from app import config
from app.rag.llm import ModelUnavailable


@lru_cache(maxsize=1)
def load():
    """Load once, on the first question, from the local cache only."""
    from sentence_transformers import CrossEncoder

    return CrossEncoder(config.RERANK_MODEL, local_files_only=True, device="cpu")


def score(question: str, texts: list[str]) -> list[float]:
    try:
        model = load()
    except (ImportError, OSError) as error:
        raise ModelUnavailable(f"Reranker not available: {error}") from error
    return model.predict([(question, text) for text in texts]).tolist()