from tests.eval_retriever import rank, summarise


def test_hit_rate_and_mrr():
    assert rank(["05_a", "10_b"], {"10"}) == 2
    assert rank(["05_a"], {"10"}) == 0
    assert summarise([1, 2, 0, 4], 4) == (0.75, 0.4375)
