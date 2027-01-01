from chromadb import Documents, EmbeddingFunction, Embeddings
from app import config
from app.rag import llm


class OllamaEmbeddings(EmbeddingFunction):
    """Chroma calls this itself when chunks are added or searched."""

    def __init__(self):
        pass

    def __call__(self, input: Documents) -> Embeddings:
        return self._embed("search_document: ", input)

    def embed_query(self, input: Documents) -> Embeddings:
        return self._embed("search_query: ", input)

    def _embed(self, prefix: str, texts) -> Embeddings:
        # nomic-embed-text expects these task prefixes
        body = {"model": config.EMBED_MODEL, "input": [prefix + t for t in texts]}
        return llm.call("/api/embed", body)["embeddings"]

    @staticmethod
    def name() -> str:
        return "mayacare-ollama"

    def get_config(self) -> dict:
        return {}

    @staticmethod
    def build_from_config(config: dict) -> "OllamaEmbeddings":
        return OllamaEmbeddings()
