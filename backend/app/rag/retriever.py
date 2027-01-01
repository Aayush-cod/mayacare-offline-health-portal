from app.rag import reranker, vector_store

CANDIDATES = 10  # fetched by similarity search
TOP_K = 4  # kept after reranking


def retrieve(question: str, k: int = TOP_K, rerank: bool = True) -> list[dict]:
    found = vector_store.search(question, CANDIDATES if rerank else k)
    if not rerank or not found:
        return found[:k]
    scores = reranker.score(question, [chunk["text"] for chunk in found])
    ranked = sorted(zip(scores, found), key=lambda pair: pair[0], reverse=True)
    return [chunk for _, chunk in ranked[:k]]