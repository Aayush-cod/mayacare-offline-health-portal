import chromadb
from chromadb.config import Settings
from app import config
from app.rag.embeddings import OllamaEmbeddings


def collection():
    client = chromadb.PersistentClient(
        path=str(config.CHROMA_DIR),
        settings=Settings(anonymized_telemetry=False),  # nothing leaves the laptop
    )
    return client.get_or_create_collection(
        "chunks", embedding_function=OllamaEmbeddings(), metadata={"hnsw:space": "cosine"})


def add(doc_id: str, date: str, texts: list[str]):
    collection().upsert(
        ids=[f"{doc_id}:{i}" for i in range(len(texts))],
        documents=texts,
        metadatas=[{"doc_id": doc_id, "date": date} for _ in texts])


def set_date(doc_id: str, date: str):
    ids = collection().get(where={"doc_id": doc_id})["ids"]
    if ids:
        collection().update(ids=ids, metadatas=[{"doc_id": doc_id, "date": date} for _ in ids])


def delete(doc_id: str):
    collection().delete(where={"doc_id": doc_id})


def search(question: str, k: int) -> list[dict]:
    found = collection().query(query_texts=[question], n_results=k)
    return [{**meta, "text": text}
            for text, meta in zip(found["documents"][0], found["metadatas"][0])]
