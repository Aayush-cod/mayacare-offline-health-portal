"""Retriever evaluation with real models: python -m tests.eval_retriever

Hit rate@k: share of questions with a correct document in the top k chunks.
MRR@k: average of 1 / position of the first correct chunk (0 if none).
"""
from app.rag import retriever

# (question, documents that answer it), labelled by reading the PDFs
CASES = [
    ("Why did I first go to the clinic?", {"01"}),
    ("Why was amlodipine stopped?", {"05"}),
    ("What did the eye check find?", {"08", "10"}),
    ("Which vaccine did I get, and when is the next one?", {"09"}),
    ("Why was I admitted to hospital?", {"07"}),
    ("Which antibiotic was I given to take home?", {"07"}),
    ("How long must I fast before my next visit?", {"10"}),
    ("What should I do with old medicine strips?", {"10"}),
    ("Why was I started on a cholesterol medicine?", {"03"}),
    ("How should I look after my feet?", {"04"}),
    ("What was my triglyceride level?", {"02", "06"}),
    ("Is my kidney function normal?", {"02", "05", "06", "10"}),
    ("What was my thyroid test result?", {"02"}),
    ("Did I have side effects when I started metformin?", {"03"}),
    ("Has the pneumonia vaccine been given?", {"09", "10"}),
]


def rank(doc_ids: list[str], correct: set[str]) -> int:
    """Position (from 1) of the first correct chunk, or 0 if none."""
    return next((i for i, d in enumerate(doc_ids, 1) if d[:2] in correct), 0)


def summarise(ranks: list[int], k: int) -> tuple[float, float]:
    found = [r for r in ranks if 0 < r <= k]
    return len(found) / len(ranks), sum(1 / r for r in found) / len(ranks)


def main(k: int = 4):
    for rerank in (False, True):
        name = "With reranker" if rerank else "Similarity only"
        ranks = []
        for question, correct in CASES:
            ids = [c["doc_id"] for c in retriever.retrieve(question, k=k, rerank=rerank)]
            ranks.append(rank(ids, correct))
            if ranks[-1] != 1:
                print(f"  rank {ranks[-1] or 'miss'}: {question}")
        print(f"\n{name} ({len(CASES)} questions)")
        for cut in (1, k):
            hit, mrr = summarise(ranks, cut)
            print(f"  hit rate@{cut} = {hit:.2f}   MRR@{cut} = {mrr:.2f}")
        print()


if __name__ == "__main__":
    main()
