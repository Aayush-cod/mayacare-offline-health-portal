from app.rag import reranker, retriever


def test_reranker_decides_the_order(client, monkeypatch):
    monkeypatch.setattr(reranker, "score", lambda q, texts: [float(i) for i in range(len(texts))])
    plain = retriever.retrieve("sugar", k=10, rerank=False)
    assert retriever.retrieve("sugar", k=2) == plain[::-1][:2]